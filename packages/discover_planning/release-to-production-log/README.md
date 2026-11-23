# Bouvet Harness Release to Production Log

Production release log and DORA deployment metrics compiled from GitHub Actions runs, releases, and deployments.

Install from GitHub:

```bash
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/release-to-production-log --target copilot
```

Includes:

- `sdlc-release-to-production-log`

MCP setup is intentionally not included.

## Guidance

- Treat release logs as audit trails that should be reproducible from source systems.
- Use deployment metrics as team signals, never to evaluate individual deployers.
