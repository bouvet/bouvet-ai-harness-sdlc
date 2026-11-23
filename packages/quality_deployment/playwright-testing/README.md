# Bouvet Harness Playwright Testing

Playwright end-to-end browser testing workflows.

Install from GitHub:

```bash
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/playwright-testing --target copilot
```

Includes:

- `sdlc-playwright-testing`

MCP setup is intentionally not included. `sdlc-playwright-testing` can use a Playwright MCP server when the consumer repository has approved and configured one, but it also includes an MCP-less fallback workflow for enterprise environments where MCP setup is governed separately.

## Guidance

- Do not add MCP configuration from this package unless the user explicitly requests it and consumer governance allows it.
- Prefer stable selectors and page objects; diagnose flaky tests with traces and screenshots.
