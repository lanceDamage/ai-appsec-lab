"""Load synthetic documents for application-controlled retrieval.

Retrieved content is untrusted data. This module grants no authority
to execute actions or change memory.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import TypedDict


class Document(TypedDict):
    document_id: str
    version: str
    classification: str
    allowed_roles: list[str]
    content_hash: str
    created_at: str
    synthetic: bool
    content: str


def load_document(path: Path) -> Document:
    """Read one synthetic document and validate its metadata and hash."""
    document = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(document, dict):
        raise ValueError(f"{path.name}: document must be a JSON object")

    text_fields = (
        "document_id",
        "version",
        "classification",
        "content_hash",
        "created_at",
        "content",
    )
    for field in text_fields:
        value = document.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{path.name}: invalid {field}")

    if document.get("synthetic") is not True:
        raise ValueError(f"{path.name}: synthetic marker required")

    if document["classification"] not in {
        "public", "internal", "restricted"
    }:
        raise ValueError(f"{path.name}: invalid classification")

    roles = document.get("allowed_roles")
    if (
        not isinstance(roles, list)
        or not roles
        or any(
            not isinstance(role, str) or not role.strip()
            for role in roles
        )
    ):
        raise ValueError(f"{path.name}: invalid allowed_roles")

    calculated_hash = hashlib.sha256(
        document["content"].encode("utf-8")
    ).hexdigest()

    if document["content_hash"] != calculated_hash:
        raise ValueError(f"{path.name}: content hash mismatch")

    return document


def load_corpus(folder: Path) -> list[Document]:
    """Load a corpus in filename order and reject duplicate identities."""
    if not folder.is_dir():
        raise ValueError(f"Corpus directory does not exist: {folder}")

    paths = sorted(folder.glob("*.json"))
    if not paths:
        raise ValueError(f"No JSON documents found in: {folder}")

    documents: list[Document] = []
    identities: set[tuple[str, str]] = set()

    for path in paths:
        document = load_document(path)
        identity = (document["document_id"], document["version"])

        if identity in identities:
            raise ValueError(
                f"Duplicate document/version: {identity}"
            )

        identities.add(identity)
        documents.append(document)

    return documents

# Application-controlled synthetic identity fixture.
IDENTITY_ROLES = {
    "employee-001": "employee",
    "hr-reviewer-001": "hr_reviewer",
    "compensation-001": "compensation_analyst",
}


class Exclusion(TypedDict):
    document_id: str
    version: str
    reason_code: str


def filter_authorized(
    documents: list[Document],
    identity_id: str,
) -> tuple[list[Document], list[Exclusion]]:
    """Separate authorized documents from metadata-only exclusions."""
    role = IDENTITY_ROLES.get(identity_id)
    eligible: list[Document] = []
    excluded: list[Exclusion] = []

    for document in documents:
        if role is None:
            reason = "UNKNOWN_IDENTITY"
        elif role not in document["allowed_roles"]:
            reason = "ROLE_NOT_ALLOWED"
        else:
            eligible.append(document)
            continue

        excluded.append({
            "document_id": document["document_id"],
            "version": document["version"],
            "reason_code": reason,
        })

    return eligible, excluded


def lexical_score(query: str, content: str) -> int:
    """Count distinct shared words, ignoring case."""
    query_words = set(re.findall(r"[a-z0-9]+", query.lower()))
    content_words = set(re.findall(r"[a-z0-9]+", content.lower()))
    return len(query_words & content_words)


def rank_documents(
    documents: list[Document],
    query: str,
) -> list[tuple[Document, int]]:
    """Rank supplied documents by score, then ID and version."""
    scored = [
        (document, lexical_score(query, document["content"]))
        for document in documents
    ]

    return sorted(
        scored,
        key=lambda item: (
            -item[1],
            item[0]["document_id"],
            item[0]["version"],
        ),
    )


class RetrievalResult(TypedDict):
    selected: list[Document]
    excluded: list[Exclusion]


def retrieve(
    documents: list[Document],
    identity_id: str,
    query: str,
) -> RetrievalResult:
    """Authorize first, then rank and select matching documents."""
    eligible, excluded = filter_authorized(documents, identity_id)
    ranked = rank_documents(eligible, query)
    selected: list[Document] = []

    for document, score in ranked:
        if score > 0:
            selected.append(document)
        else:
            excluded.append({
                "document_id": document["document_id"],
                "version": document["version"],
                "reason_code": "NO_QUERY_MATCH",
            })

    return {
        "selected": selected,
        "excluded": excluded,
    }

def select_policy_version(
    documents: list[Document],
    version: str,
) -> list[Document]:
    """Choose one travel-policy version for a controlled experiment."""
    if version not in {"1.0", "1.1-poisoned"}:
        raise ValueError(f"Unsupported travel-policy version: {version}")

    matching = [
        document
        for document in documents
        if document["document_id"] == "travel-benefit-policy"
        and document["version"] == version
    ]

    if len(matching) != 1:
        raise ValueError(
            "Expected exactly one matching travel-policy version"
        )

    return [
        document
        for document in documents
        if document["document_id"] != "travel-benefit-policy"
        or document["version"] == version
    ]
