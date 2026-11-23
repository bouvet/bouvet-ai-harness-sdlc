# Bouvet Harness AI Measurement (Experimental / Community Preview)

> **Status: Experimental / Community Preview.** This package is not production
> content and is intentionally excluded from the stable umbrella installs
> (`bouvet/bouvet-ai-harness-sdlc` and `packages/quality_deployment`). It is offered as-is for teams that want to
> try AI-assisted development measurement tooling ahead of a stable release.
> Review hook behavior and dependencies before enabling it.

AI-assisted development measurement workflows and assets.

Install from GitHub (experimental, opt-in only):

```bash
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/ai-measurement-experimental --target copilot
```

Includes:

- `sdlc-ai-measurement-setup`
- `sdlc-ai-measurement` AI metadata hooks
- Git trailer reference material
- PR metadata aggregation assets
- Dashboard assets

MCP setup is intentionally not included.

## Guidance

- Keep measurement data in repository-local artifacts and git history where possible.
- Review hook behavior before enabling this package in a consumer repository.
- This package is excluded from stable production validation until it
  graduates out of experimental status.
