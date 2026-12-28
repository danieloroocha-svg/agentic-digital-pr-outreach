import unittest
from pydantic import ValidationError
from agent import fixture_assess, validated_url
from models import Assessment

class OutreachTests(unittest.TestCase):
    def test_unrelated(self):
        self.assertEqual(fixture_assess("Travel photography").score, 0)
    def test_relevant(self):
        self.assertEqual(fixture_assess("agency workflow automation reporting operations tools").score, 100)
    def test_schema_range(self):
        with self.assertRaises(ValidationError):
            Assessment(score=101,rationale="This is invalid")
    def test_local_host(self):
        with self.assertRaises(ValueError):
            validated_url("https://127.0.0.1/private")
    def test_non_https(self):
        with self.assertRaises(ValueError):
            validated_url("http://example.com")

if __name__=="__main__": unittest.main()
