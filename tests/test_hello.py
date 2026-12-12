import unittest

from ai_appsec_lab.hello import run_hello_world


class HelloWorldTests(unittest.TestCase):
    def test_safe_hello_world(self) -> None:
        request = "Summarize the synthetic travel policy"

        result = run_hello_world(request)

        self.assertTrue(result["run_id"])
        self.assertEqual(result["user_request"], request)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(
            result["outcome"],
            "Hello from the DRG lab. No external action was performed.",
        )


if __name__ == "__main__":
    unittest.main()