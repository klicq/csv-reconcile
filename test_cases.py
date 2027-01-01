from datetime import date, timedelta
from io import StringIO
import json
from pathlib import Path
from unittest import TestCase

from maintenance import cases
from reconcile import compare


class DifferentialTests(TestCase):
    def check_batch(self, batch):
        for case in batch:
            with self.subTest(category=case["category"], keys=case["keys"]):
                result = compare(StringIO(case["before"], newline=""),
                                 StringIO(case["after"], newline=""), case["keys"])
                self.assertEqual(result, case["expected"])

    def test_published_batch(self):
        self.check_batch(json.loads(Path("cases.json").read_text(encoding="utf-8")))

    def test_generated_combinations(self):
        for i in range(100):
            self.check_batch(cases(date(2026, 1, 1) + timedelta(days=i)))
