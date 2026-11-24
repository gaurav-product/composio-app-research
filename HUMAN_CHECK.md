# Human spot-check (do this before submitting, ~30 min)

For each app, open the evidence link(s), check the three values against the vendor's own docs, and mark Y (matches) or N (wrong, with the right value).
Then tell Claude the results (or fill data/human_check.json) and rebuild the page.

## 41. Shopify
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `self-serve-free`  → Y / N: ____
- [ ] **verdict**: `ready`  → Y / N: ____
  - auth: https://shopify.dev/docs/apps/build/authentication-authorization
  - access: https://shopify.dev/docs/apps/build/stores/development-stores.md
  - api: https://shopify.dev/docs/api/admin-graphql

## 11. Zendesk
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `self-serve-trial`  → Y / N: ____
- [ ] **verdict**: `ready`  → Y / N: ____
  - auth: https://developer.zendesk.com/api-reference/introduction/security-and-auth/
  - access: https://developer.zendesk.com/documentation/api-basics/getting-started/getting-a-trial-or-sponsored-account-for-development/
  - mcp: https://support.zendesk.com/hc/en-us/articles/10497779528730

## 21. Slack
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `self-serve-free`  → Y / N: ____
- [ ] **verdict**: `ready-with-friction`  → Y / N: ____
  - auth: https://docs.slack.dev/authentication
  - api: https://docs.slack.dev/changelog/2025/05/29/rate-limit-changes-for-non-marketplace-apps
  - mcp: https://docs.slack.dev/ai/slack-mcp-server/

## 31. Google Ads
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `admin-approval`  → Y / N: ____
- [ ] **verdict**: `ready-with-friction`  → Y / N: ____
  - access: https://developers.google.com/google-ads/api/docs/access-levels
  - auth: https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server
  - mcp: https://developers.google.com/google-ads/api/docs/developer-toolkit/mcp-server

## 71. Notion
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `self-serve-free`  → Y / N: ____
- [ ] **verdict**: `ready`  → Y / N: ____
  - auth: https://developers.notion.com/docs/authorization
  - access: https://developers.notion.com/docs/authorization
  - api: https://developers.notion.com/reference/intro

## 81. Stripe
- [ ] **primary_auth**: `API key`  → Y / N: ____
- [ ] **access**: `self-serve-free`  → Y / N: ____
- [ ] **verdict**: `ready`  → Y / N: ____
  - auth: https://docs.stripe.com/api/authentication
  - access: https://docs.stripe.com/api/authentication
  - api: https://docs.stripe.com/mcp

## 36. Klaviyo
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `self-serve-free`  → Y / N: ____
- [ ] **verdict**: `ready`  → Y / N: ____
  - auth: https://developers.klaviyo.com/en/docs/authenticate_
  - access: https://developers.klaviyo.com/en/docs/create-a-test-account
  - mcp: https://developers.klaviyo.com/en/docs/klaviyo_mcp_server

## 92. Otter AI
- [ ] **primary_auth**: `OAuth2`  → Y / N: ____
- [ ] **access**: `partner-gated`  → Y / N: ____
- [ ] **verdict**: `ready-with-friction`  → Y / N: ____
  - mcp: https://claude.com/connectors/otter-ai
  - mcp: https://openai.com/business/plugins/otter-ai/
  - access: https://www.businesswire.com/news/home/20251007385147/en
