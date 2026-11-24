"""Research agent: researches every app in data/apps.json and writes data/raw/<id>.json.

Each app is one Claude agent loop with two kinds of tools:
  * Claude's server-side web search + web fetch (to open official docs and pricing pages)
  * Composio session tools (meta tools that let the agent find and run Composio toolkits,
    e.g. a search or scraping toolkit, when the built-in fetch is blocked)

The prompt and JSON schema live in prompts/researcher.md, so the same instructions drive
every run. Output is validated against the allowed values before it is saved; anything
that fails validation, or comes back with confidence "low" or a needs_human note, is
queued in data/human_queue.json for a person to check.

Usage:
  python agent/research.py                 # all 100 apps
  python agent/research.py --ids 1 2 3     # a few apps
  python agent/research.py --concurrency 8
"""
import argparse
import concurrent.futures as cf
import json
import os
import pathlib
import re
import sys

import anthropic
from composio import Composio
from composio_anthropic import AnthropicProvider

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODEL = os.getenv("RESEARCH_MODEL", "claude-sonnet-5-5")
# Server-side tool versions change over time; override with env vars if the API rejects these.
WEB_SEARCH = {"type": os.getenv("WEB_SEARCH_TOOL", "web_search_20250305"), "name": "web_search", "max_uses": 8}
WEB_FETCH = {"type": os.getenv("WEB_FETCH_TOOL", "web_fetch_20250910"), "name": "web_fetch", "max_uses": 8}

ALLOWED = {
    "access": {"self-serve-free", "self-serve-trial", "paid-plan", "admin-approval", "partner-gated", "no-public-api"},
    "api_breadth": {"broad", "moderate", "narrow", "none"},
    "official_mcp": {"official", "community-only", "none-found"},
    "verdict": {"ready", "ready-with-friction", "needs-outreach", "not-buildable"},
    "confidence": {"high", "medium", "low"},
}

PROMPT = (ROOT / "prompts" / "researcher.md").read_text()


def extract_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("no JSON object in model output")
    return json.loads(m.group(0))


def validate(rec: dict) -> list[str]:
    problems = [f"{k}={rec.get(k)!r}" for k, ok in ALLOWED.items() if rec.get(k) not in ok]
    if not rec.get("evidence"):
        problems.append("no evidence URLs")
    return problems


def research_one(app: dict, composio: Composio, provider: AnthropicProvider, client: anthropic.Anthropic) -> dict:
    session = composio.create(user_id="app-research")
    tools = [WEB_SEARCH, WEB_FETCH, *session.tools()]
    messages = [{"role": "user", "content": f"{PROMPT}\n\nApp to research:\n{json.dumps(app)}"}]

    for _ in range(20):  # hard cap on agent turns
        resp = client.messages.create(model=MODEL, max_tokens=4096, tools=tools, messages=messages)
        if resp.stop_reason != "tool_use":
            break
        # Composio tools run client-side; web search/fetch run server-side and need no handling.
        results = provider.handle_tool_calls(response=resp, session=session)
        tool_uses = [b for b in resp.content if b.type == "tool_use"]
        messages.append({"role": "assistant", "content": resp.content})
        messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": tu.id, "content": json.dumps(r)}
            for tu, r in zip(tool_uses, results)
        ]})

    text = "".join(b.text for b in resp.content if b.type == "text")
    rec = extract_json(text)
    rec.update(id=app["id"], app=app["app"], category=app["category"])
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", type=int, nargs="*")
    ap.add_argument("--concurrency", type=int, default=5)
    args = ap.parse_args()

    apps = json.loads((ROOT / "data" / "apps.json").read_text())
    if args.ids:
        apps = [a for a in apps if a["id"] in set(args.ids)]

    provider = AnthropicProvider()
    composio = Composio(provider=provider)
    client = anthropic.Anthropic()
    out_dir = ROOT / "data" / "raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    queue = []

    with cf.ThreadPoolExecutor(args.concurrency) as pool:
        futs = {pool.submit(research_one, a, composio, provider, client): a for a in apps}
        for fut in cf.as_completed(futs):
            app = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:  # keep going; the failure becomes a human task
                queue.append({"id": app["id"], "app": app["app"], "reason": f"agent error: {e}"})
                continue
            problems = validate(rec)
            if problems or rec.get("confidence") == "low" or rec.get("needs_human"):
                queue.append({"id": rec["id"], "app": rec["app"],
                              "reason": "; ".join(problems) or rec.get("needs_human") or "low confidence"})
            (out_dir / f"{rec['id']:03d}.json").write_text(json.dumps(rec, indent=1))
            print(f"{rec['id']:>3} {rec['app']:<28} {rec.get('access'):<17} {rec.get('verdict')}", flush=True)

    (ROOT / "data" / "human_queue.json").write_text(json.dumps(sorted(queue, key=lambda q: q["id"]), indent=1))
    print(f"\n{len(queue)} apps queued for a human check -> data/human_queue.json")


if __name__ == "__main__":
    sys.exit(main())
