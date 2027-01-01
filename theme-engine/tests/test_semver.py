import unittest

from edgar_vault_theme.semver import parse_range, satisfies


class SemverTests(unittest.TestCase):
    def test_evaluates_conjoined_range(self):
        rule = parse_range(">=1.33.0 <2.0.0")
        self.assertTrue(satisfies("1.38.0", rule))
        self.assertFalse(satisfies("2.0.0", rule))
        self.assertFalse(satisfies("1.32.9", rule))


if __name__ == "__main__":
    unittest.main()
