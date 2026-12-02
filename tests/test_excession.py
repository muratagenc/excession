import unittest

from excession import __main__ as app


class Basics(unittest.TestCase):
    def test_run(self):
        self.assertEqual(app.main(["run"]), 0)


if __name__ == "__main__":
    unittest.main()
