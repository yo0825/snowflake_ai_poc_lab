"""Offline only. Produces SQL text or scores a local CSV. Python 3.10+."""
import argparse
import csv
import json
import math
import re
from pathlib import Path

LABELS = ("CHANGE", "CLAIM", "PAY", "REVIEW")
PROMPT = ("問い合わせを分類し、英大文字のラベル1個だけを返す。"
          "CHANGE=登録情報の変更、CLAIM=給付金の請求や審査、PAY=支払い・引落し、"
          "REVIEW=複数の依頼または不明。否定された依頼は無視する。問い合わせ：")


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


CASES = load(Path(__file__).with_name("cases.csv"))
GOLD = {r["id"]: r["gold"] for r in CASES}
if len(CASES) != 10 or len(GOLD) != 10 or set(GOLD.values()) != set(LABELS):
    raise ValueError("Unexpected benchmark fixture")


def rule(body):
    hits = [k for k, words in zip(LABELS, ("住所|変更", "請求|給付|審査", "支払|引き落とし|残高"))
            if re.search(words, body)]
    return hits[0] if len(hits) == 1 else "REVIEW"


def sql(model):
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", model):
        raise ValueError("Check model ID")
    values = ",\n".join("(%d, '%s')" % (int(r["id"]), r["body"].replace("'", "''")) for r in CASES)
    return f"""-- Manual, billable. Only after approval of this model and these ten inputs.
WITH samples AS (SELECT column1 AS case_id, column2 AS body FROM VALUES
{values})
SELECT case_id AS "id",
       TO_JSON(AI_COMPLETE(
         model => '{model}',
         prompt => '{PROMPT}' || body,
         model_parameters => {{'temperature': 0, 'max_tokens': 32}},
         show_details => TRUE
       )::VARIANT) AS "response"
FROM samples ORDER BY case_id;"""


def parse(rows):
    predictions, usage, models = {}, [], set()
    for row in rows:
        key = row["id"]
        if key not in GOLD or key in predictions:
            raise ValueError("Unexpected or duplicate ID")
        predictions[key] = ""
        try:
            data = json.loads(row["response"])
            if isinstance(data, str):
                data = json.loads(data)
            models.add(data["model"])
            usage.append(tuple(int(data["usage"][k]) for k in ("prompt_tokens", "completion_tokens")))
            predictions[key] = data["choices"][0]["messages"].strip()
        except (TypeError, KeyError, IndexError, ValueError, AttributeError):
            continue
    if len(models) > 1:
        raise ValueError("Separate different models")
    return predictions, list(models), list(map(sum, zip(*usage))) if len(usage) == 10 else None


def score(pred, cost=None):
    if cost is not None and (cost < 0 or not math.isfinite(cost)):
        raise ValueError("Invalid cost")
    n = len(GOLD)
    correct = sum(pred.get(i) == y for i, y in GOLD.items())
    f1 = {}
    for label in LABELS:
        tp = sum(pred.get(i) == y == label for i, y in GOLD.items())
        f1[label] = 2 * tp / (list(GOLD.values()).count(label) + list(pred.values()).count(label))
    return dict(n=n, correct=correct, accuracy=correct/n, macro_f1=sum(f1.values())/len(f1),
                f1=f1, invalid_rate=sum(pred.get(i) not in LABELS for i in GOLD)/n,
                missed_ids=[i for i, y in GOLD.items() if pred.get(i) != y],
                review_missed_ids=[i for i,y in GOLD.items() if y=="REVIEW" and pred.get(i)!="REVIEW"],
                cost_per_case=cost/n if cost is not None else None,
                cost_per_correct=cost/correct if cost is not None and correct else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--sql")
    group.add_argument("--rule", action="store_true")
    group.add_argument("--csv")
    parser.add_argument("--cost", type=float)
    args = parser.parse_args()
    if args.sql:
        print(sql(args.sql))
    elif args.rule:
        print(json.dumps(score({r["id"]: rule(r["body"]) for r in CASES}), indent=2))
    else:
        pred, models, tokens = parse(load(args.csv))
        print(json.dumps(dict(models=models, input_output_tokens=tokens, **score(pred, args.cost)), indent=2))
