"""Targeted grading controls. Run with python -m unittest test_text_trials."""
import unittest

from text_trials import assess


class GradeControls(unittest.TestCase):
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
