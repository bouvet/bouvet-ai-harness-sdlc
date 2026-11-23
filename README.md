# Bouvet AI Harness

A harness for AI in the software delivery lifecycle that provides consistent,
effective, and measurable results.

## Quick Start

[Agent Package Manager (APM)](https://microsoft.github.io/apm/) is the
distribution mechanism. Earlier plugins are decommissioned for this repository
and will not receive further updates.

Install the full SDLC harness:

```sh
apm install bouvet/bouvet-ai-harness-sdlc
apm compile
```

Install a single SDLC phase:

```sh
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning
apm install bouvet/bouvet-ai-harness-sdlc/packages/development
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment
apm install bouvet/bouvet-ai-harness-sdlc/packages/operations_monitor
```

Or install individual packages:

```sh
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/backlog-azure-devops
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/architecture-decision-records
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/tech-radar
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/integration-register
apm install bouvet/bouvet-ai-harness-sdlc/packages/discover_planning/release-to-production-log
apm install bouvet/bouvet-ai-harness-sdlc/packages/development/it-technology-minor-evaluate
apm install bouvet/bouvet-ai-harness-sdlc/packages/development/harness-improvement-from-context
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/playwright-testing
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/threat-modelling
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/repo-compliance
apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/pr-feedback-triage
apm install bouvet/bouvet-ai-harness-sdlc/packages/operations_monitor/bug-triage
apm install bouvet/bouvet-ai-harness-sdlc/packages/operations_monitor/post-mortem
```

Bouvet packages do not restrict APM `targets`, so they deploy to every harness
your project targets. If APM does not autodetect the intended coding harness,
pass `--target copilot` or `--target claude`.

## Customer-Owned Usage Boundary

This repository distributes APM artifacts: instructions, agents, skills,
configuration, and supporting templates. It does not provide LLM inference,
hosted runtime services, customer-system access, provider subscriptions, or
commercial licenses for referenced third-party services.

When the harness is used for customer work or customer data, inference,
accounts, tenants, credentials, subscriptions, commercial agreements, data
classification decisions, permitted regions, retention, telemetry settings, and
metered usage are the responsibility of the customer unless a separate written
agreement says otherwise. Users should run the harness only with
customer-approved tenants, identities, tools, and data classifications.

Some packages reference optional external tools or integrations. Enabling those
integrations may require customer-provided accounts, API keys, subscriptions, or
provider agreements. Any provider terms, licensing requirements, and incurred
costs belong to the customer environment unless separately agreed.

## What's in the APM Packages?

The packages are grouped by the four phases of the software delivery lifecycle
so repositories can install a whole phase or only what they need. All
distributed skills use the `sdlc-` prefix. The table below is the complete
package and skill inventory; each package README describes its dependencies
and external runtime boundaries.

Each phase folder is an umbrella package that installs all of its stable
packages; every package below can also be installed on its own with
`apm install bouvet/bouvet-ai-harness-sdlc/<package path>`.

| Phase | Package | Skill |
| --- | --- | --- |
| [Discovery & planning](packages/discover_planning/) | [`packages/discover_planning/backlog-azure-devops`](packages/discover_planning/backlog-azure-devops/) | `sdlc-delivery-backlog-management` |
| | [`packages/discover_planning/architecture-decision-records`](packages/discover_planning/architecture-decision-records/) | `sdlc-architecture-decision-records` |
| | [`packages/discover_planning/tech-radar`](packages/discover_planning/tech-radar/) | `sdlc-it-technology-lifecycle-status` |
| | [`packages/discover_planning/integration-register`](packages/discover_planning/integration-register/) | `sdlc-solution-integration-register` |
| | [`packages/discover_planning/release-to-production-log`](packages/discover_planning/release-to-production-log/) | `sdlc-release-to-production-log` |
| [Development](packages/development/) | [`packages/development/it-technology-minor-evaluate`](packages/development/it-technology-minor-evaluate/) | `sdlc-it-technology-minor-evaluate` |
| | [`packages/development/harness-improvement-from-context`](packages/development/harness-improvement-from-context/) | `sdlc-harness-improvement-from-context` |
| [Quality & deployment](packages/quality_deployment/) | [`packages/quality_deployment/playwright-testing`](packages/quality_deployment/playwright-testing/) | `sdlc-playwright-testing` |
| | [`packages/quality_deployment/threat-modelling`](packages/quality_deployment/threat-modelling/) | `sdlc-threat-modelling` |
| | [`packages/quality_deployment/repo-compliance`](packages/quality_deployment/repo-compliance/) | `sdlc-github-repo-compliance-check` |
| | [`packages/quality_deployment/pr-feedback-triage`](packages/quality_deployment/pr-feedback-triage/) | `sdlc-pr-feedback-triage` |
| [Operations & monitoring](packages/operations_monitor/) | [`packages/operations_monitor/bug-triage`](packages/operations_monitor/bug-triage/) | `sdlc-bug-triage` |
| | [`packages/operations_monitor/post-mortem`](packages/operations_monitor/post-mortem/) | `sdlc-post-mortem` |

The experimental `ai-measurement-experimental` package is listed separately
below.

## Experimental / Community Preview

The following components remain in this repository but are **not stable
production content**. They are excluded from the default stable umbrella
install (`apm install bouvet/bouvet-ai-harness-sdlc`) and from stable
production validation. Use them opt-in and at your own risk;
their shape, location, and lifecycle may still change, including a future move
to a separate repository.

| Component | Purpose | Status |
| --- | --- | --- |
| [`packages/quality_deployment/ai-measurement-experimental`](packages/quality_deployment/ai-measurement-experimental/) | AI-assisted development metrics, trailers, hooks, PR aggregation, and dashboard setup | Experimental / Community Preview — install explicitly with `apm install bouvet/bouvet-ai-harness-sdlc/packages/quality_deployment/ai-measurement-experimental` |

## Contributing

The Bouvet AI Harness is developed and maintained by Bouvet. Contributions are
handled internally in Bouvet, and this repository does not accept issues or pull
requests. There is no public support channel.

### Reporting Bugs

Bugs are handled internally in Bouvet. Bouvet employees report
them to the Bouvet AI Enablement Team.

## Security

Security vulnerabilities can be reported by anyone. Follow
[SECURITY.md](SECURITY.md) for private reporting and coordinated disclosure.

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for
details.