"""Load researcher output: per-app files (data/raw/001.json) or batch files (data/raw/ids_001_010.json)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_records() -> list[dict]:
    recs: dict[int, dict] = {}
    for p in sorted((ROOT / "data" / "raw").glob("*.json")):
        data = json.loads(p.read_text())
        for r in data if isinstance(data, list) else [data]:
            recs[int(r["id"])] = r
    return [recs[i] for i in sorted(recs)]
