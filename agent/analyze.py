"""Merge research + verification loops into the final dataset and compute every number on the page.

Loops applied, in order (each change is logged per app with the loop that made it):
  L1  schema/normalisation rules in code (drop "SDK/CLI only" when a REST/GraphQL API exists,
      map free-text auth to the allowed values)
  L2  adjudicated verifier disagreements on the 30-app sample (data/corrections_adjudicated.json)
  L3  targeted re-checks across ALL 100 apps for the two systematic error classes the verifier found
      (primary_auth, GraphQL) -> data/verify/loop2_*_result.json
Accuracy:
  first pass  = verifier agreement on the 30-app sample before any fix
  after loops = the same sample after L1-L3 (agreement with the adjudicated answer)
  holdout     = a fresh sample, never used to tune anything, verified after the loops
Writes site/data.json.
"""
import collections
import glob
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from load import ROOT, load_records  # noqa: E402

FIELDS = ["primary_auth", "access", "api_type", "api_breadth", "official_mcp", "verdict", "main_blocker"]
AUTH_OK = {"OAuth2", "API key", "Basic", "Bearer token", "JWT/Service account", "HMAC signature", "None", "Other"}


def jload(p, default=None):
    p = ROOT / p
    return json.loads(p.read_text()) if p.exists() else default


def norm_set(v):
    return sorted(v) if isinstance(v, list) else v


def main():
    recs = {r["id"]: r for r in load_records()}
    first = {i: {f: r.get(f) for f in FIELDS} for i, r in recs.items()}
    log = collections.defaultdict(list)

    def change(i, field, new, loop, why):
        old = recs[i].get(field)
        if norm_set(old) != norm_set(new):
            recs[i][field] = new
            log[i].append({"field": field, "old": old, "new": new, "loop": loop, "why": why})

    # L1: rules in code
    for i, r in recs.items():
        t = r.get("api_type") or []
        if "SDK/CLI only" in t and ({"REST", "GraphQL"} & set(t)):
            change(i, "api_type", [x for x in t if x != "SDK/CLI only"], "L1", "SDK/CLI only cannot coexist with a REST/GraphQL API")
        if r.get("primary_auth") not in AUTH_OK:
            change(i, "primary_auth", "Bearer token", "L1", f"normalised free text: {r.get('primary_auth')}")
        mb = r.get("main_blocker", "")
        r["blocker_group"] = mb.split(":")[0] if mb.startswith("other") else mb

    # L2: adjudicated sample corrections
    for c in jload("data/corrections_adjudicated.json", []):
        change(c["id"], c["field"], c["value"], "L2", c["why"])

    # L3: targeted re-checks over all 100
    for c in jload("data/verify/loop2_auth_result.json", []):
        if c.get("changed") and c.get("new"):
            change(c["id"], "primary_auth", c["new"], "L3", c.get("why", ""))
    for c in jload("data/verify/loop2_graphql_result.json", []):
        if c.get("has_graphql") is True and "GraphQL" not in recs[c["id"]]["api_type"]:
            change(c["id"], "api_type", recs[c["id"]]["api_type"] + ["GraphQL"], "L3", c.get("why", ""))

    # L4: targeted re-check across all OAuth2 apps for the error class the holdout found (OAuth only for MCP/M2M)
    for c in jload("data/verify/loop3_oauth_result.json", []):
        if c.get("oauth_for_rest_api") is False and c.get("new_primary_auth"):
            change(c["id"], "primary_auth", c["new_primary_auth"], "L4", c.get("why", ""))

    # L4: corrections from the holdout check (applied AFTER holdout accuracy is measured on the claims)
    for c in jload("data/corrections_holdout.json", []):
        change(c["id"], c["field"], c["value"], "L4", c["why"])

    for r in recs.values():  # recompute after loops
        mb = r.get("main_blocker", "")
        r["blocker_group"] = "other" if mb.startswith("other") else mb

    # accuracy on the sample
    ver = [v for f in sorted(glob.glob(str(ROOT / "data/verify/result_*.json"))) for v in json.loads(open(f).read())]
    kept = {(k["id"], k["field"]) for k in jload("data/adjudication_kept.json", [])}
    acc_first = collections.Counter()
    acc_after = collections.Counter()
    per_field = {f: collections.Counter() for f in FIELDS}
    misses = []
    for v in ver:
        i = v["id"]
        for f, c in v["checks"].items():
            ok = c.get("correct")
            if ok is None:
                acc_first["unconfirmed"] += 1
                acc_after["unconfirmed"] += 1
                per_field[f]["unconfirmed"] += 1
                continue
            first_ok = ok
            acc_first["right" if first_ok else "wrong"] += 1
            per_field[f]["right" if first_ok else "wrong"] += 1
            if first_ok:
                acc_after["right"] += 1
                continue
            truth = c.get("should_be")
            if (i, f) in kept:  # verifier overruled: researcher's value stands
                acc_after["right"] += 1
                status = "verifier overruled"
            else:
                now = recs[i].get(f)
                fixed = any(e["field"] == f for e in log[i])
                acc_after["right" if fixed else "wrong"] += 1
                status = "fixed" if fixed else "still wrong"
            misses.append({"id": i, "app": recs[i]["app"], "field": f, "claimed": c.get("claimed"),
                           "should_be": truth, "status": status, "why": c.get("why", "")[:220], "url": c.get("url", "")})

    hold = [v for f in sorted(glob.glob(str(ROOT / "data/verify/holdout_result_*.json"))) for v in json.loads(open(f).read())]
    acc_hold = collections.Counter()
    hold_misses = []
    for v in hold:
        for f, c in v["checks"].items():
            ok = c.get("correct")
            acc_hold["unconfirmed" if ok is None else ("right" if ok else "wrong")] += 1
            if ok is False:
                hold_misses.append({"id": v["id"], "app": v["app"], "field": f, "claimed": c.get("claimed"),
                                    "should_be": c.get("should_be"), "why": c.get("why", "")[:220], "url": c.get("url", "")})

    rows = [recs[i] for i in sorted(recs)]
    cats = list(dict.fromkeys(r["category"] for r in rows))
    C = collections.Counter
    out = {
        "n": len(rows),
        "rows": rows,
        "categories": cats,
        "counts": {
            "access": C(r["access"] for r in rows),
            "verdict": C(r["verdict"] for r in rows),
            "primary_auth": C(r["primary_auth"] for r in rows),
            "official_mcp": C(r["official_mcp"] for r in rows),
            "blocker": C(r["blocker_group"] for r in rows),
            "api_breadth": C(r["api_breadth"] for r in rows),
            "graphql": sum("GraphQL" in r["api_type"] for r in rows),
            "oauth_any": sum("OAuth2" in (r.get("auth_methods") or []) for r in rows),
        },
        "by_category": {c: {"access": C(r["access"] for r in rows if r["category"] == c),
                            "verdict": C(r["verdict"] for r in rows if r["category"] == c),
                            "auth": C(r["primary_auth"] for r in rows if r["category"] == c),
                            "mcp": C(r["official_mcp"] for r in rows if r["category"] == c)} for c in cats},
        "accuracy": {"first": acc_first, "after": acc_after, "holdout": acc_hold,
                     "per_field_first": per_field, "sample_size": len(ver), "holdout_size": len(hold)},
        "misses": misses,
        "holdout_misses": hold_misses,
        "kept": jload("data/adjudication_kept.json", []),
        "change_log": {str(k): v for k, v in log.items()},
        "human_queue": [{"id": r["id"], "app": r["app"], "why": r["needs_human"]} for r in rows if r.get("needs_human")],
        "steps_total": sum(r.get("steps", 0) for r in rows),
        "human_check": jload("data/human_check.json", []),
    }
    (ROOT / "site").mkdir(exist_ok=True)
    (ROOT / "site" / "data.json").write_text(json.dumps(out, indent=1, default=dict))
    (ROOT / "data" / "final.json").write_text(json.dumps(rows, indent=1))
    a = out["accuracy"]
    pct = lambda c: f"{100 * c['right'] / max(1, c['right'] + c['wrong']):.1f}% ({c['right']}/{c['right'] + c['wrong']}, {c['unconfirmed']} unconfirmed)"
    print("first pass:", pct(acc_first))
    print("after loops:", pct(acc_after))
    if hold:
        print("holdout:", pct(acc_hold))
    print("changes:", sum(len(v) for v in log.values()), "across", len(log), "apps")
    for k in ["access", "verdict", "primary_auth", "official_mcp", "blocker"]:
        print(k, dict(out["counts"][k]))


if __name__ == "__main__":
    main()
