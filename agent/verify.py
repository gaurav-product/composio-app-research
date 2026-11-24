"""Verification loop: an independent verifier agent re-checks a stratified sample.

1. Pick the sample: every app the researcher marked low/medium confidence or needs_human,
   plus a random draw stratified by category (seeded, so it is reproducible).
2. Run the verifier prompt (prompts/verifier.md) on each sampled app with fresh web access.
   The verifier never sees the researcher's reasoning, only its claimed values.
3. Write data/verify/<id>.json. analyze.py turns these into first-pass accuracy, applies
   the corrections, and reports final accuracy after a human adjudicates disagreements.

Usage:
  python agent/verify.py --per-category 2 --seed 7
"""
import argparse
import json
import pathlib
import random
import sys

import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from research import MODEL, ROOT, WEB_FETCH, WEB_SEARCH, extract_json  # noqa: E402
from load import load_records  # noqa: E402

PROMPT = (ROOT / "prompts" / "verifier.md").read_text()
FIELDS = ["primary_auth", "access", "api_type", "api_breadth", "official_mcp", "verdict", "main_blocker"]


def pick_sample(recs: list[dict], per_category: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    flagged = [r for r in recs if r.get("confidence") != "high" or r.get("needs_human")]
    by_cat: dict[str, list[dict]] = {}
    for r in recs:
        by_cat.setdefault(r["category"], []).append(r)
    drawn = [r for cat in sorted(by_cat) for r in rng.sample(by_cat[cat], min(per_category, len(by_cat[cat])))]
    seen, sample = set(), []
    for r in flagged + drawn:
        if r["id"] not in seen:
            seen.add(r["id"])
            sample.append(r)
    return sorted(sample, key=lambda r: r["id"])


def verify_one(rec: dict, client: anthropic.Anthropic) -> dict:
    claim = {k: rec.get(k) for k in ["id", "app", "category", *FIELDS]}
    messages = [{"role": "user", "content": f"{PROMPT}\n\nClaimed values:\n{json.dumps(claim)}"}]
    resp = client.messages.create(model=MODEL, max_tokens=4096, tools=[WEB_SEARCH, WEB_FETCH], messages=messages)
    return extract_json("".join(b.text for b in resp.content if b.type == "text"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-category", type=int, default=2)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()

    sample = pick_sample(load_records(), args.per_category, args.seed)
    client = anthropic.Anthropic()
    out = ROOT / "data" / "verify"
    out.mkdir(parents=True, exist_ok=True)
    for rec in sample:
        res = verify_one(rec, client)
        (out / f"{rec['id']:03d}.json").write_text(json.dumps(res, indent=1))
        wrong = [f for f, c in res["checks"].items() if c.get("correct") is False]
        print(f"{rec['id']:>3} {rec['app']:<28} {'OK' if not wrong else 'DISAGREE: ' + ', '.join(wrong)}")


if __name__ == "__main__":
    main()
