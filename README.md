# Composio app research agent (AI Product Ops take-home)

This agent researches what it takes to turn an app into an agent toolkit. For each of 100 apps it finds:
the auth method, whether credentials are self-serve or gated, the API surface, whether an MCP server exists,
and a buildability verdict. Every answer cites a docs URL. Verifier agents then check the answers, and the
patterns across all 100 are published as one HTML page.

**Live case study:** https://gaurav-product.github.io/composio-app-research/

## How it works

| Step | File | What it does |
|---|---|---|
| Prompt + schema | `prompts/researcher.md` | One prompt and strict definitions for every app, so all 100 answers can be compared |
| Research | `agent/research.py` | One Claude agent loop per app (parallel). Tools: Claude web search/fetch + Composio session tools. Output is validated against allowed values, and anything invalid, low-confidence or flagged goes to `data/human_queue.json` |
| Verify | `agent/verify.py`, `prompts/verifier.md` | Fresh verifier agents re-check 7 fields on a stratified, seeded sample from primary sources. They see only the claimed values, not the researcher's reasoning |
| Loops + numbers | `agent/analyze.py` | L1: rules in code. L2: adjudicated sample corrections. L3: targeted re-checks across all 100 for each repeatable error class. Then it computes the patterns and the first-pass, after-loops and holdout accuracy |
| Page | `agent/build_site.py`, `site/template.html` | Injects the data into a single self-contained `index.html` |
| Human | `HUMAN_CHECK.md` | Hand spot-check of 8 apps x 3 fields against the docs. Results go into `data/human_check.json` and show on the page |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...   # Claude
export COMPOSIO_API_KEY=...    # free at composio.dev
python agent/research.py --concurrency 5     # -> data/raw/NNN.json, data/human_queue.json
python agent/verify.py --per-category 3      # -> data/verify/NNN.json
python agent/analyze.py                      # -> data/final.json, site/data.json
python agent/build_site.py                   # -> index.html
```

`RESEARCH_MODEL`, `WEB_SEARCH_TOOL` and `WEB_FETCH_TOOL` env vars override the model and the server-tool versions.

## How the data in this repo was produced

The submitted dataset came from running the same prompt and schema (`prompts/*.md`) with Claude research
agents: 10 in parallel, one per category, 485 doc lookups in total. The raw output is in
`data/raw/ids_*.json`. Five independent verifier agents then checked a 30-app sample (`data/verify/result_*.json`).
Two targeted loops followed (`data/verify/loop2_*`), and three more verifier agents checked a fresh 15-app
holdout sample (`data/verify/holdout_result_*.json`). `agent/research.py` and `agent/verify.py` are the
standalone, rerunnable version of that pipeline.

## Known limits

- Accuracy is measured on samples (30 + 15 apps), not all 100.
- Some vendor docs only render with JavaScript or block bots (Intuit, Ramp, Gumroad, systeme.io). Those answers rest on fewer sources and are flagged.
- "Paygent Connect" could not be matched to a single product.
- The definitions are judgment calls (does a trial count as "ready"? is a docs-only MCP "official"?). They are stated in `prompts/researcher.md`, and the page names where they matter.
