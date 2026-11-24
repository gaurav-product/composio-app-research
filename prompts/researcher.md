# Researcher prompt (used for every app, by the run and by agent/research.py)

You research ONE app so a team can decide whether to build an AI-agent toolkit for it.
Use web search and open the app's OFFICIAL developer docs. Every field must be backed by a URL you
actually opened. Prefer official docs over blogs. If you cannot confirm something, say "unknown" and
lower confidence; never guess.

Return ONLY a JSON object with exactly these keys:

```json
{
  "id": 0,
  "app": "",
  "category": "",
  "one_liner": "what it does, max 15 words",
  "auth_methods": ["OAuth2" | "API key" | "Basic" | "Bearer token" | "JWT/Service account" | "HMAC signature" | "Session/login only" | "None" | "Other"],
  "primary_auth": "the one a third-party agent integration would use",
  "auth_notes": "one short sentence, e.g. scopes, PKCE, token per workspace",
  "access": "self-serve-free | self-serve-trial | paid-plan | admin-approval | partner-gated | no-public-api",
  "access_notes": "one sentence: exactly what a developer must do to get working credentials",
  "api_type": ["REST" | "GraphQL" | "SOAP" | "gRPC" | "WebSocket" | "SDK/CLI only" | "None"],
  "api_breadth": "broad | moderate | narrow | none",
  "official_mcp": "official | community-only | none-found",
  "mcp_notes": "URL or name of the MCP server if any",
  "verdict": "ready | ready-with-friction | needs-outreach | not-buildable",
  "main_blocker": "none | paid plan | app review/approval | partnership | no public API | enterprise-only | rate limits/quotas | other: <text>",
  "evidence": [{"field": "auth|access|api|mcp", "url": "https://...", "note": "what this page shows"}],
  "confidence": "high | medium | low",
  "needs_human": "empty string, or why a human must check (e.g. docs behind login, pricing unclear)"
}
```

## Definitions (apply strictly so results are comparable)

access
- self-serve-free: any developer can sign up and create credentials at no cost (free tier, free dev account or sandbox).
- self-serve-trial: credentials are self-serve but only on a time-limited trial.
- paid-plan: API access requires a paid subscription/plan (no free or trial path to the API).
- admin-approval: credentials need an app review, verification or approval step by the vendor before real use
  (e.g. Meta app review, Google Ads developer token approval, Amazon SP-API developer registration).
- partner-gated: need to contact sales / join a partner program to get API access.
- no-public-api: no documented public API.

verdict
- ready: self-serve-free or trial credentials + documented API broad enough for useful agent actions.
- ready-with-friction: buildable today but with a real hurdle (paid plan, approval review for production,
  narrow API, strict quotas).
- needs-outreach: blocked on a partnership/sales conversation with the vendor.
- not-buildable: no usable public API.

api_breadth: broad = most core objects readable and writable; moderate = core objects but gaps;
narrow = a handful of endpoints; none = no API.

official_mcp: "official" only if the vendor itself publishes/hosts the MCP server.
