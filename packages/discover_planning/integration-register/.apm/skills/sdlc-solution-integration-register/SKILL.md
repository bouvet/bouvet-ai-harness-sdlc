---
name: sdlc-solution-integration-register
description: "Create, update, and review the solution's integration register — a Docusaurus-friendly markdown documentation set that maps every system-to-system integration, API, event flow, and external dependency. Use this skill whenever the user mentions integration register, system integrations, API inventory, external systems, third-party integrations, data exchange, data flow mapping, integration overview, integration documentation, what systems do we integrate with, add a new integration, onboard an external API, map dependencies, or audit integration docs. Also use when the user wants a Mermaid diagram of system-to-system data flows. DO NOT USE FOR: internal module dependencies within a monorepo (use standard architecture docs), or infrastructure/network topology diagrams."
---

# Solution Integration Register

Create and maintain a Docusaurus-friendly integration register that documents every system-to-system integration, API, event flow, and external dependency for a solution. The register lives in `{{DOCS_ROOT}}/solution-integration-register/` and produces one markdown file per integration, an overview index with a summary table and Mermaid data flow diagram, and a Docusaurus sidebar category.

## Output location

Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``) before reading or creating files; trim any trailing slash. Never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`, e.g. `decisions`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

This matters because integrations are where systems break. When an external API changes its contract, when an event bus loses messages, when an auth token expires — the team that can quickly look up "what talks to what, how, and who owns it" recovers faster than the team that has to reverse-engineer it from code.

---

## Workflow

Follow these steps in order. Each step builds on the previous one.

### Step 1 — Discover Integrations

If `{{DOCS_ROOT}}/solution-integration-register/` already exists, read `index.md` and the existing `int-NNN-*.md` files first. Update entries in place, keep existing IDs stable (new integrations get the next free number), and preserve the established structure rather than regenerating the register. Check accepted ADRs for decisions that govern integration patterns (protocols, auth, messaging) so new entries stay consistent with them.

Interview the user (or scan the codebase) to identify all integration points. Ask about:

- **Inbound APIs**: What external systems push data into the solution? (webhooks, file drops, event subscriptions)
- **Outbound APIs**: What external systems does the solution call? (REST, gRPC, SOAP, GraphQL)
- **Event/message flows**: What message brokers or event buses are used? (Azure Service Bus, RabbitMQ, Kafka)
- **Identity/auth providers**: How do users and services authenticate? (Entra ID, Auth0, Okta, OAuth2 client credentials)
- **Shared services and public registries**: Any shared platform services or public/government registries? (email or notification service, address lookup, payment provider)
- **Databases shared with other systems**: Any databases read/written by other teams or solutions?
- **Batch/file integrations**: Scheduled file transfers, SFTP drops, CSV imports/exports?

For each integration found, capture at minimum: name, source, target, protocol, and direction.

### Step 2 — Scaffold the Register Structure

Create the output folder with Docusaurus sidebar metadata:

**`{{DOCS_ROOT}}/solution-integration-register/_category_.json`**
```json
{
  "label": "Integration Register",
  "position": {{SIDEBAR_POSITION}},
  "collapsed": false
}
```

**`{{DOCS_ROOT}}/solution-integration-register/index.md`** — the overview page (template below).

**`{{DOCS_ROOT}}/solution-integration-register/int-NNN-kebab-name.md`** — one file per integration (template below).

### Step 3 — Write the Overview Page

Create `index.md` with a summary table and a Mermaid data flow diagram. This is the page stakeholders will look at first — it should answer "what talks to what?" at a glance.

#### Overview Template

```markdown
---
title: Integration Register
sidebar_position: 1
tags: [integration, architecture]
---

# Integration Register: {{SOLUTION_NAME}}

**Last updated**: {{DATE}}
**Owner**: {{TEAM_OR_PERSON}}

## Summary

{{One or two sentences describing the solution and its role in the larger ecosystem.}}

## Register

| ID | Integration Name | Source | Target | Protocol | Auth | Status |
|----|-----------------|--------|--------|----------|------|--------|
| [INT-001](int-001-kebab-name.md) | {{NAME}} | {{SOURCE}} | {{TARGET}} | {{PROTOCOL}} | {{AUTH}} | {{STATUS}} |

## Data Flow

The diagram below shows how data moves between {{SOLUTION_NAME}} and its external systems.

```mermaid
flowchart LR
    subgraph solution["{{SOLUTION_NAME}}"]
        API["API Layer"]
        BUS["Event Bus"]
    end

    EXT1["{{EXTERNAL_SYSTEM_1}}"] -->|"{{PROTOCOL}}: {{DATA_DESCRIPTION}}"| API
    API -->|"{{PROTOCOL}}: {{DATA_DESCRIPTION}}"| EXT2["{{EXTERNAL_SYSTEM_2}}"]
    BUS -->|"{{PROTOCOL}}: {{EVENT_DESCRIPTION}}"| EXT3["{{EXTERNAL_SYSTEM_3}}"]
```

## Status Definitions

| Status | Meaning |
|--------|---------|
| **Planned** | Approved and in development, not yet live |
| **Active** | In production and actively used |
| **Deprecated** | Still functional but being phased out — do not build new dependencies |
| **Retired** | Decommissioned and no longer available |
```

### Step 4 — Document Each Integration

Create one markdown file per integration using the detailed template below. The file name follows the pattern `int-NNN-kebab-name.md` (e.g., `int-001-todo-api-reminder-email.md`).

#### Individual Integration Template

```markdown
---
title: "{{INTEGRATION_NAME}}"
sidebar_position: {{POSITION}}
tags: [integration]
---

# {{INTEGRATION_NAME}} ({{ID}})

## Overview

- **Source**: {{SOURCE_SYSTEM}}
- **Target**: {{TARGET_SYSTEM}}
- **Direction**: {{Unidirectional | Bidirectional}}
- **Pattern**: {{Request-Response | Fire-and-Forget | Pub-Sub | Batch}}
- **Frequency**: {{Real-time | Near-real-time | Scheduled (cron) | On-demand}}

## Technical Details

- **Protocol**: {{REST | gRPC | SOAP | SFTP | AMQP | Event Stream | GraphQL}}
- **Endpoint / topic**: {{URL, queue name, or topic name}}
- **Authentication**: {{OAuth2 | OIDC | API Key | mTLS | SAML | None}}
- **Data format**: {{JSON | XML | CSV | Avro | Protobuf}}

## Data Contract

- **Schema reference**: {{Link to OpenAPI spec, GraphQL schema, AsyncAPI spec, or XSD}}
- **Key fields**: {{List the critical fields the integration depends on}}
- **PII included**: {{Yes / No — if yes, list the fields}}

PII matters because it triggers GDPR obligations — data processor agreements, access logging, deletion routines, and breach notification requirements all hinge on whether personal data crosses this integration boundary.

- **Versioning strategy**: {{URL path | Header | Content negotiation}}

Document versioning strategy so that when the provider releases a breaking change, the team knows whether to update the URL, switch a header, or negotiate content type — rather than discovering at runtime.

## Reliability

- **SLA**: {{Uptime percentage or "Best effort"}}
- **Timeout**: {{Seconds}}
- **Retry policy**: {{Retry count and backoff strategy, e.g., "3 retries, exponential backoff 1s/2s/4s"}}
- **Circuit breaker**: {{Yes / No — if yes, describe threshold}}

A circuit breaker prevents a failing external system from cascading failures into the solution. Without one, a slow or unresponsive upstream API can exhaust connection pools and thread queues, taking down unrelated parts of the system.

- **Fallback behavior**: {{What happens when this integration is unavailable}}

## Ownership

- **Source team**: {{Team name}} ({{Contact}})
- **Target team**: {{Team name}} ({{Contact}})
- **Support channel**: {{Slack channel, Teams channel, or email}}

## Dependencies

- {{List other integrations this one depends on, e.g., "Requires INT-002 (Entra ID) for authentication tokens"}}
```

### Step 5 — Review the Register

Run through this checklist for each integration. The checklist is grouped by concern area so that different reviewers (developer, security, ops) can focus on their section.

#### Technical Completeness

- [ ] Integration has a unique ID and descriptive name
- [ ] Source and target systems are clearly identified
- [ ] Protocol, auth method, and data format are documented
- [ ] Data contract or schema reference exists and is linked

#### Security & Privacy

- [ ] PII / sensitive data fields are explicitly flagged
- [ ] Authentication method is appropriate for the data sensitivity
- [ ] Data processor agreement is in place (if PII crosses organizational boundaries)

#### Operational Readiness

- [ ] SLA and timeout are defined
- [ ] Retry and circuit breaker strategy are documented
- [ ] Fallback behavior is described
- [ ] Monitoring and alerting are configured
- [ ] Integration is tested in a non-production environment

#### Governance

- [ ] Ownership and support contacts are current
- [ ] Deprecation plan exists (if the integration is being phased out)
- [ ] The integration is visible in the overview Mermaid diagram
- [ ] The integration is consistent with accepted ADRs (or a deviation is flagged)
