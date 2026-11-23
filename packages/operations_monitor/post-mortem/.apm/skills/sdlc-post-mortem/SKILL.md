---
name: sdlc-post-mortem
description: "Draft blameless post-mortem incident reports and publish them as Docusaurus-compatible markdown under the project's configured docs root (`incident-reports/`). Use whenever there has been a production incident, outage, service disruption, degraded performance, data quality issue, or security event that needs structured documentation. Also use for incident reviews, root cause analysis, blameless retrospectives, outage reports, downtime reports, or when someone says 'let's do a post-mortem'. USE FOR: sdlc-post-mortem, post-mortem, incident report, incident review, root cause analysis, blameless retrospective, outage report, production incident, service disruption, downtime report, what went wrong, we had an incident, write up the outage, document the failure. DO NOT USE FOR: release notes (use release-notes), retrospectives about process improvement without a specific incident, or general project status updates."
---

# Post-Mortem Skill

Draft blameless post-mortem reports for production incidents and publish them to `{{DOCS_ROOT}}/incident-reports/` in Docusaurus-compatible markdown.

## Output location

Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``) before reading or creating files; trim any trailing slash. Never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`, e.g. `decisions`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

## Required workflow

1. **Determine the next number.** Scan `{{DOCS_ROOT}}/incident-reports/` for existing report files. Find the highest 4-digit number prefix, then add 1. Zero-pad to 4 digits (e.g., `0003` → `0004`). If the directory does not exist, create it and start at `0001`.
2. **Build the title.** Compose the title as: `Application — Incident Type — YYYY-MM-DD`. For example: `Todo API — Downtime — 2026-03-04`.
3. **Create the file.** Name it `NNNN-title-in-kebab-case.md` in `{{DOCS_ROOT}}/incident-reports/`. For example: `0004-todo-api-downtime-2026-03-04.md`.
4. **Fill in all sections** using the template below. If the team already has an incident template or earlier reports in `{{DOCS_ROOT}}/incident-reports/`, match their structure and conventions instead.
5. **Gather timeline data** from the user — ask probing questions about detection, response, communication, and resolution. The timeline is the backbone of a good post-mortem. Corroborate it with source systems where available instead of relying on memory alone:
   - Deployments and pipeline runs around the incident window: `gh run list --created "{{START}}..{{END}}" --json databaseId,displayTitle,conclusion,createdAt,headSha,actor` (or `sdlc-release-to-production-log` for the release history)
   - Related issues and PRs: `gh issue list --search "{{KEYWORDS}} created:{{START}}..{{END}}"` and `gh pr list --state merged --search "merged:{{START}}..{{END}}"`
   - Alerts, logs, and chat threads the user can link or paste
6. **Track the actions.** After the user confirms the action table, offer to create one GitHub Issue per action and write the links back into the **Issue link** column:

   ```bash
   gh issue create --title "Post-mortem {{NNNN}}: {{ACTION}}" --body "From {{DOCS_ROOT}}/incident-reports/{{FILE}}. Category: {{Prevent|Detect|Mitigate}}. Due: {{YYYY-MM-DD}}." --label "post-mortem"
   ```

   Use the repository's existing labels; only create a `post-mortem` label if the user agrees.

## Incident types

Use these standard categories in the report title and tags. Pick the one that best describes the primary impact:

| Type | Definition |
|------|-----------|
| **Downtime** | Service completely unavailable for all end-users |
| **Instability** | Service degraded or intermittently unavailable for some users |
| **Data Quality** | Incorrect, missing, or out-of-sync data between systems |
| **Security** | Unauthorized access, data exposure, or security control failure |

## Severity levels

Classify every incident with a severity level. This drives response expectations and helps teams prioritize follow-up actions:

| Severity | Criteria | Expected response |
|----------|----------|-------------------|
| **P1 — Critical** | Complete outage, data loss, or security breach | Immediate, all-hands response |
| **P2 — Major** | Major feature broken, significant user-facing degradation | Response within 1 hour |
| **P3 — Minor** | Minor feature broken, workaround available | Response within 1 business day |
| **P4 — Low** | Cosmetic issue, minimal user impact | Normal priority |

## Incident report template

Write the report using this template. The Docusaurus frontmatter ensures it renders correctly in the documentation site.

````markdown
---
title: "{{Application}} — {{Incident Type}} — {{YYYY-MM-DD}}"
sidebar_position: {{NNNN}}
tags: [incident-report, {{severity}}, {{incident-type-kebab}}, {{application-kebab}}]
---

# {{Application}} — {{Incident Type}} — {{YYYY-MM-DD}}

## Summary

| Field | Detail |
|-------|--------|
| **Date** | {{YYYY-MM-DD}} |
| **Duration** | {{HH:MM}} – {{HH:MM}} UTC ({{Xh Ym}}) |
| **Severity** | {{P1 / P2 / P3 / P4}} |
| **Status** | {{Resolved / Monitoring / Ongoing}} |
| **Users affected** | {{Number or percentage}} |
| **Services affected** | {{List of services}} |

:::tip Guideline for the summary
Keep it factual and scannable. The summary table is the first thing stakeholders read — it should answer "how bad was it?" at a glance. Use UTC times so there is no ambiguity across time zones.
:::

## Executive summary

{{Write 3–5 sentences in business language: what happened, what users experienced, how it was communicated, and how it was resolved.}}

:::tip Audience: business owners and end-users
Write as if the reader has no technical background. Focus on user impact and business consequences, not implementation details. Mention how users were notified (status page, email, Slack) and when service was restored.
:::

## Root cause

{{Describe the underlying systemic cause, not just the trigger. Link to relevant code changes, configuration diffs, or external dependencies.}}

:::tip Go deeper than the trigger
The proximate cause ("a bad deploy") is rarely the full story. Use the **5 Whys** technique: keep asking "why did that happen?" until you reach a systemic gap — missing tests, insufficient monitoring, unclear runbooks, or process gaps. A good root cause section explains why the system allowed this failure to happen and why it wasn't caught earlier.
:::

## Timeline

| Time (UTC) | Event | Description |
|------------|-------|-------------|
| {{HH:MM}} | 🔔 Detection | {{How the incident was first detected — alert, user report, monitoring}} |
| {{HH:MM}} | 🔍 Investigation | {{Who started investigating and initial findings}} |
| {{HH:MM}} | 📢 Communication | {{How users/stakeholders were notified}} |
| {{HH:MM}} | 🔧 Mitigation | {{What was done to reduce impact}} |
| {{HH:MM}} | ✅ Resolution | {{What resolved the incident}} |
| {{HH:MM}} | 📊 Confirmed stable | {{When metrics returned to baseline}} |

:::tip The timeline is the backbone
Reconstruct events from logs, chat messages, and alerts — don't rely on memory alone. Include uncomfortable moments (slow detection, wrong initial diagnosis) because that's where the best learnings hide. Use UTC timestamps consistently.
:::

## Actions

Actions to address the root cause and reduce the likelihood of recurrence:

| # | Action | Category | Owner | Due date | Status | Issue link |
|---|--------|----------|-------|----------|--------|------------|
| 1 | {{Action description}} | {{Prevent / Detect / Mitigate}} | {{Role or name}} | {{YYYY-MM-DD}} | {{Open / Done}} | {{GitHub Issue link}} |

:::tip Make actions concrete and tracked
Every action needs an owner, a due date, and a link to a GitHub Issue so it doesn't get lost. Categorize each action:
- **Prevent** — stop this class of incident from recurring (e.g., add input validation)
- **Detect** — catch it faster next time (e.g., add an alert threshold)
- **Mitigate** — reduce blast radius if it does recur (e.g., add circuit breaker)

Vague actions like "be more careful" or "improve monitoring" are not useful — specify what exactly will be monitored and what threshold triggers an alert.
:::

## Lessons learned

- **What went well**: {{What helped — fast detection, good communication, effective runbooks}}
- **What could be improved**: {{What slowed response or increased impact}}
- **What we will do differently**: {{Concrete changes to process, tooling, or architecture}}

## Appendix

- Related logs: {{Link to log query or dashboard}}
- Monitoring dashboards: {{Link}}
- Related PRs/commits: {{Link}}
- Communication thread: {{Link to Slack thread, email, or status page update}}
````

## Writing a good post-mortem

### Blameless culture matters

Post-mortems exist to improve systems, not to assign blame. When people feel safe being honest about mistakes, the team gets better root cause analysis and more actionable follow-ups. Frame everything around "what failed in the system?" rather than "who made the mistake?". Use roles ("the on-call engineer", "the deploying team") rather than individual names in negative contexts.

### Root cause analysis

- **Use the 5 Whys** — keep asking "why?" until you reach systemic causes, not just the immediate trigger
- **Look for contributing factors** — incidents rarely have a single root cause. A deploy went bad AND monitoring didn't catch it AND the rollback procedure was unclear
- **Include what slowed detection and recovery**, not just what broke — those gaps are often the most valuable learnings

### Timeliness over perfection

Write the post-mortem within 48 hours while details are fresh. A timely 80% draft is far more valuable than a polished report written two weeks later when everyone has forgotten the details. Review past post-mortems periodically to spot recurring themes — if the same root cause keeps appearing, the previous actions weren't sufficient.

**DO**:
- ✅ Write within 48 hours while memory is fresh
- ✅ Include the full timeline, even uncomfortable parts
- ✅ Share broadly — transparency builds trust and cross-team learning
- ✅ Review open follow-up actions in the next team meeting
- ✅ Cross-reference past post-mortems to identify patterns

**DON'T**:
- ❌ Skip the post-mortem because "it was a small incident" — small incidents reveal systemic issues too
- ❌ Leave action items without owners or due dates
- ❌ Write vague actions like "be more careful" — make them concrete and measurable
- ❌ Name individuals in blame context — focus on systems and processes

## Example: Complete incident report

This is what a finished report looks like:

````markdown
---
title: "Todo API — Downtime — 2026-02-18"
sidebar_position: 3
tags: [incident-report, p2, downtime, todo-api]
---

# Todo API — Downtime — 2026-02-18

## Summary

| Field | Detail |
|-------|--------|
| **Date** | 2026-02-18 |
| **Duration** | 14:32 – 15:47 UTC (1h 15m) |
| **Severity** | P2 |
| **Status** | Resolved |
| **Users affected** | ~30% of API requests failed |
| **Services affected** | Todo API, Todo web app |

## Executive summary

On February 18th, approximately 30% of requests to the Todo API began failing with timeout errors starting at 14:32 UTC. Users of the Todo web app experienced error pages and were unable to load, add, or complete todos. The operations team was alerted within 6 minutes and began investigating. The root cause was identified as database connection pool exhaustion caused by a new background job. The issue was mitigated by increasing the pool size and permanently fixed by correcting connection disposal in the background job. Service was fully restored by 15:47 UTC.

## Root cause

A background job deployed that morning (`PR #1234`) opened database connections for batch processing but did not properly dispose of them after use. Under normal load this was not immediately visible, but as the job ran through its queue during peak hours, it gradually consumed all available connections in the pool. Once the pool was exhausted, new API requests could not acquire a connection and timed out.

**Why wasn't this caught?**
1. The background job passed unit tests — but there were no integration tests exercising connection lifecycle under load.
2. Connection pool metrics existed but had no alert threshold configured — the team only monitored request-level errors.
3. The staging environment has a smaller dataset, so the job completed before pool pressure became visible.

## Timeline

| Time (UTC) | Event | Description |
|------------|-------|-------------|
| 14:32 | 🔔 Detection | PagerDuty alert fired for elevated 500 error rate on Todo API |
| 14:38 | 🔍 Investigation | On-call engineer began investigating; initially suspected upstream dependency |
| 14:45 | 📢 Communication | Status page updated to "Investigating degraded API performance" |
| 14:52 | 🔍 Investigation | Identified connection pool at 100% utilization; correlated with new background job |
| 15:05 | 📢 Communication | Stakeholders notified via Slack; status page updated with root cause |
| 15:15 | 🔧 Mitigation | Deployed config change increasing connection pool from 20 to 50 |
| 15:30 | 🔧 Mitigation | Deployed hotfix for connection disposal in background job (PR #1247) |
| 15:47 | ✅ Resolution | Error rates returned to baseline; status page updated to "Resolved" |

## Actions

| # | Action | Category | Owner | Due date | Status | Backlog link |
|---|--------|----------|-------|----------|--------|--------------|
| 1 | Add alert on connection pool utilization > 80% | Detect | @ops-team | 2026-02-25 | Done | [#221](https://github.com/org/repo/issues/221) |
| 2 | Add integration test for connection lifecycle in background jobs | Prevent | @backend-team | 2026-02-22 | Done | [#222](https://github.com/org/repo/issues/222) |
| 3 | Audit all background jobs for proper connection disposal | Prevent | @backend-team | 2026-03-01 | Open | [#223](https://github.com/org/repo/issues/223) |
| 4 | Add connection pool metrics to Grafana dashboard | Detect | @ops-team | 2026-02-28 | Done | [#224](https://github.com/org/repo/issues/224) |

## Lessons learned

- **What went well**: Alerts caught the elevated error rate within 6 minutes. Clear escalation path meant the right people were investigating quickly. Status page communication kept stakeholders informed.
- **What could be improved**: Initial investigation went down the wrong path (suspected upstream dependency) — better connection pool visibility would have saved ~14 minutes. No integration tests caught the connection leak before production.
- **What we will do differently**: Add connection pool utilization to the standard deployment checklist. Require integration tests for any code that manages database connections directly.

## Appendix

- Related logs: [Log Analytics query — 2026-02-18 14:00–16:00](https://example.org/logs)
- Monitoring dashboards: [Todo API — Grafana](https://example.org/grafana)
- Related PRs: [PR #1234 (introduced)](https://example.org/pr/1234), [PR #1247 (fix)](https://example.org/pr/1247)
- Communication thread: [#incident-2026-02-18 Slack channel](https://example.org/slack)
````
