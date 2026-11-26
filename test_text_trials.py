"""Targeted grading controls. Run with python -m unittest test_text_trials."""
import json
from pathlib import Path
import unittest

from text_trials import assess, evidence


class GradeControls(unittest.TestCase):
    def test_registered_file_reader_controls(self):
        from recipient_checks import READERS
        for study in (Path(__file__).resolve().parent / "experiments").glob("*/pilot.json"):
            plan = json.loads(study.read_text(encoding="utf8"))
            if plan.get("kind") not in READERS:
                continue
            controls = list(plan["controls"].values())
            for i, control in enumerate(controls):
                with self.subTest(study=study.parent.name, fixture=i):
                    kind, key = plan["kind"], control["expected"]
                    valid = control["valid"]
                    self.assertTrue(all(assess(valid, key, kind).values()))
                    self.assertFalse(assess(controls[i - 1]["valid"], key, kind)["recipient_result"])
                    fenced = "```text\n" + valid + "\n```"
                    self.assertTrue(assess(fenced, key, kind)["payload_result"])
                    self.assertFalse(assess("", key, kind)["recipient_result"])

    def test_each_form_gets_its_own_instruction(self):
        case = {"input": "same receipt", "expected": []}
        plan = {"instruction": "copy printed amounts", "cases": {"original": case,
                "cashbook": {**case, "instruction_override": "compute net cash"}}}
        self.assertEqual(evidence(None, plan, "original")[0], "copy printed amounts\n\nsame receipt")
        self.assertEqual(evidence(None, plan, "cashbook")[0], "compute net cash\n\nsame receipt")

    def test_all_quantities_and_tie_preference(self):
        key={"first":1,"options":["a","b"],"best":[["a"],["a","b"],["b"]]}
        good="from,to,option\n1,2,a\n3,3,b"
        self.assertTrue(all(assess(good,key,"ranges").values()))
        tie=assess("from,to,option\n1,1,a\n2,3,b",key,"ranges")
        self.assertTrue(tie["minimum_cost"])
        self.assertFalse(tie["tie_preference"])
        self.assertFalse(assess(good+"\n2,2,a",key,"ranges")["coverage"])
        self.assertFalse(assess("from,to,option\n1,2,a",key,"ranges")["minimum_cost"])

    def test_review_label_and_format_are_distinct(self):
        key={"label":"SEND"}
        self.assertEqual(assess("**SEND**",key,"decision"),{"decision":True,"first_line_format":False})
        self.assertFalse(assess("SENDER",key,"decision")["decision"])
        self.assertFalse(assess("REVISE\nNeeds a change.",key,"decision")["decision"])

    def test_time_and_requested_format(self):
        self.assertEqual(assess("9:05","09:05","start"), {"start_time":True,"format":False})
        self.assertEqual(assess("09:05","09:05","start"), {"start_time":True,"format":True})
        self.assertFalse(assess("09:05 or 10:05","09:05","start")["start_time"])

    def test_csv_quoting_duplicates_and_empty_due(self):
        answer = [["item","owner","due"],["keys","Kim",""],["list, final","Jan","Friday"],
                  ["keys","Kim",""]]
        ok = 'item,owner,due\n"list, final",Jan,Friday\nkeys,Kim,\nkeys,Kim,'
        self.assertEqual(assess(ok,answer,"csv"), {"header":True,"rows":True})
        self.assertFalse(assess(ok.rsplit("\n",1)[0],answer,"csv")["rows"])
        self.assertFalse(assess(ok.replace("keys,Kim,","keys,Kim,Friday"),answer,"csv")["rows"])
        self.assertFalse(assess(ok.replace("item,owner,due\n",""),answer,"csv")["header"])
        self.assertFalse(assess('item,owner,due\n"unterminated',answer,"csv")["rows"])


if __name__ == "__main__":
    unittest.main()
