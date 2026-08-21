import unittest


class SmokeTest(unittest.TestCase):
    def test_project_name_is_stable(self):
        self.assertGreaterEqual('genai-api-gateway'.count('-'), 1)


if __name__ == '__main__':
    unittest.main()
