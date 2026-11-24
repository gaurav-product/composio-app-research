# Verifier prompt (independent second pass)

You are checking another agent's research on ONE app. You do NOT trust it. For each field below, open the
app's official docs/pricing pages yourself (do not just reopen the cited URLs; find the primary page) and
decide whether the claimed value is correct under the definitions in researcher.md.

Fields to check: primary_auth, access, api_type, api_breadth, official_mcp, verdict, main_blocker.

Return ONLY JSON:

```json
{
  "id": 0,
  "app": "",
  "checks": {
    "primary_auth": {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "access":       {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "api_type":     {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "api_breadth":  {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "official_mcp": {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "verdict":      {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""},
    "main_blocker": {"claimed": "", "correct": true, "should_be": "", "url": "https://...", "why": ""}
  },
  "evidence_urls_ok": true,
  "notes": ""
}
```

Rules: "correct": true only if the primary source supports it. If the claim is arguable (e.g. trial vs free
dev sandbox), mark false and explain in "why". If you cannot confirm either way, set "correct": null.
For api_type compare as a set ("REST" vs ["REST","GraphQL"] is wrong if GraphQL is officially offered).
