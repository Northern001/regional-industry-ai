import json
import unittest
from pathlib import Path

import yaml

from app.manufacturing import ManufacturabilityService

ROOT=Path(__file__).resolve().parents[1]


class ManufacturingFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=json.loads((ROOT/"data/manufacturing_cases.json").read_text(encoding="utf-8"))
        cls.rules=yaml.safe_load((ROOT/"config/craft_rules.yaml").read_text(encoding="utf-8"))

    def test_all_ten_fixture_expectations_match_rules(self):
        self.assertEqual(len(self.cases),10)
        service=ManufacturabilityService(self.rules,self.cases)
        for case in self.cases:
            with self.subTest(concept=case["concept_id"]):
                result=service.evaluate(case["concept_id"])
                self.assertEqual(result["ai_assessment"]["status"],case["expected"])
                if case["expected"]=="not_manufacturable":
                    self.assertTrue(result["ai_assessment"]["violations"])
                    self.assertTrue(result["ai_assessment"]["suggestions"])
                self.assertEqual(result["craft_review"]["state"],"pending")

    def test_exact_failure_reasons_and_suggestions(self):
        service=ManufacturabilityService(self.rules,self.cases)
        expected={
            "C002":("wall thickness 0.5 mm is below the 0.8 mm process minimum","Increase wall thickness"),
            "C003":("relief depth 18 mm exceeds the 12 mm safe tool reach","Reduce depth"),
            "C006":("9 enamel cells exceed the 6-cell demo kiln fixture","Merge adjacent cells"),
            "C008":("blank width 360 mm exceeds the 300 mm machine bed","Reduce width"),
        }
        self.assertEqual(len(expected),4)
        for concept_id,(reason,suggestion) in expected.items():
            with self.subTest(concept=concept_id):
                result=service.evaluate(concept_id)
                self.assertEqual(result["ai_assessment"]["violations"][0]["reason"],reason)
                self.assertIn(suggestion,result["ai_assessment"]["suggestions"][0])

    def test_craft_review_is_a_real_record(self):
        service=ManufacturabilityService(self.rules,self.cases)
        service.evaluate("C002")
        reviewed=service.review("C002",{"decision":"rejected","reviewer_role":"synthetic jewelry craft reviewer","note":"Wall redesign required before release."})
        self.assertEqual(reviewed["craft_review"]["state"],"completed")
        self.assertEqual(reviewed["craft_review"]["decision"],"rejected")
        self.assertIn("Wall redesign",reviewed["craft_review"]["note"])

    def test_review_requires_role_and_note(self):
        service=ManufacturabilityService(self.rules,self.cases)
        with self.assertRaises(ValueError):
            service.review("C001",{"decision":"approved"})


if __name__=="__main__":
    unittest.main()
