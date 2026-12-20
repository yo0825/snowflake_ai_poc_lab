import unittest
import json
from benchmark import GOLD, CASES, parse, score, rule, sql


class TestBenchmark(unittest.TestCase):
    def test_perfect(self):
        rows = [dict(id=i, response=json.dumps(dict(model="mock", usage=dict(
            prompt_tokens=2, completion_tokens=1), choices=[dict(messages=y)]))) for i,y in GOLD.items()]
        preds, _, tokens = parse(rows)
        self.assertEqual(tokens,[20,10])
        self.assertEqual(score(preds)["macro_f1"], 1)
        self.assertEqual(score(preds, 2)["cost_per_correct"], .2)

    def test_json_string(self):
        row = dict(id="1", response=json.dumps(json.dumps(dict(model="mock", usage=dict(prompt_tokens=2, completion_tokens=1), choices=[dict(messages="CHANGE")]))))
        self.assertEqual(parse([row])[0]["1"], "CHANGE")

    def test_missing(self):
        self.assertEqual(score({})["review_missed_ids"], ["4","8"])
        preds, _, tokens = parse([dict(id="1", response="bad")])
        self.assertIsNone(tokens)
        self.assertEqual(score(preds)["invalid_rate"],1)
        self.assertIsNone(score(preds, 10)["cost_per_correct"])

    def test_invalid(self):
        row = dict(id="3",response="")
        with self.assertRaises(ValueError):
            parse([row,row])
        with self.assertRaises(ValueError):
            parse([dict(id="11",response="")])
        with self.assertRaises(ValueError):
            sql("invalid'")

    def test_baseline(self):
        self.assertEqual(score({r["id"]:rule(r["body"]) for r in CASES})["missed_ids"], ["5","6"])
        self.assertEqual(sql("mock").count("AI_COMPLETE("),1)
