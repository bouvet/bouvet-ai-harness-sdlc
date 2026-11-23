---
name: sdlc-release-to-production-log
description: "Retrieve and compile a log of all production releases by analyzing CI/CD pipeline runs in GitHub Actions — capturing release dates, versions, deployers, and deployment status. Use when the user needs a production release history, wants to audit deployment frequency, or needs to document release activity for a time period. Triggers on mentions of production release log, deployment history, release audit, release tracking, or deployment log. DO NOT USE FOR staging-only deployments, pre-release builds, or CI test runs that do not deploy to production."
---

# Production Release Log

Compile a comprehensive log of production releases by querying GitHub Actions workflow runs, release tags, and deployment events. Produces a structured markdown report with per-release details and summary statistics including DORA deployment frequency metrics.

> **MCP Note:** The GitHub MCP server tools (`github-mcp-server-actions_list`, `github-mcp-server-actions_get`, `github-mcp-server-get_job_logs`, etc.) can be used as alternatives to the `gh` CLI commands shown below. Choose whichever is available in your session.

## Output location

The report is normally returned in chat. If the user wants it kept for sprint reviews or audits, write it to `{{DOCS_ROOT}}/release-logs/YYYY-MM-DD-release-log.md` (date = end of the reported period) and match any existing reports in that folder. Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``); trim any trailing slash and never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

---

## Scope Boundary

**In scope:**
- GitHub Actions workflow runs that deploy to production
- GitHub Releases and tags associated with production deployments
- GitHub Deployments API for environment-aware repos
- Deployment frequency, success rate, and DORA metrics

**Out of scope:**
- Non-production environments (unless explicitly requested)
- CI-only workflows (build, lint, test) that do not deploy
- Infrastructure-as-code changes without an associated deployment run
- External deployment tools not integrated with GitHub Actions

---

## Workflow

### 1. Identify Deployment Workflow(s)

Discover which GitHub Actions workflows handle production deployments.

```bash
# List all workflows
gh workflow list --all

# Find deployment-related workflows
gh workflow list --all --json name,id,path | jq '[.[] | select(.name | test("deploy|release|prod|cd"; "i"))]'

# Check workflow files for deployment triggers/jobs
gh api repos/{{OWNER}}/{{REPO}}/actions/workflows --jq '.workflows[] | {id, name, path, state}'
```

Ask the user to confirm which workflow(s) represent production deployments. Common patterns:
- `deploy.yml`, `cd.yml`, `release.yml`, `deploy-production.yml`
- Workflows triggered by `release` events or `push` to `main`/`production` branches
- Workflows with jobs named `deploy-prod`, `production`, `release`

If the repo uses GitHub Environments:

```bash
gh api repos/{{OWNER}}/{{REPO}}/environments --jq '.environments[] | {name, id}'
```

### 2. Query Workflow Runs

Fetch completed deployment runs for the requested time period.

```bash
# List completed runs for deployment workflow
gh run list --workflow={{WORKFLOW_FILE}} --status=completed --limit={{LIMIT}} \
  --json databaseId,displayTitle,conclusion,createdAt,updatedAt,headBranch,headSha,event,actor

# Filter by date range
gh run list --workflow={{WORKFLOW_FILE}} --status=completed --limit=200 \
  --json databaseId,displayTitle,conclusion,createdAt,updatedAt,headBranch,headSha,event,actor \
  --jq '[.[] | select(.createdAt >= "{{START_DATE}}" and .createdAt <= "{{END_DATE}}")]'

# Get run details including duration
gh run view {{RUN_ID}} --json databaseId,displayTitle,conclusion,createdAt,updatedAt,headSha,event,actor,jobs

# Calculate duration
gh run view {{RUN_ID}} --json createdAt,updatedAt --jq '"\(.createdAt) → \(.updatedAt)"'
```

**Filtering options:**

| Filter | `gh` CLI Flag / jq Filter | Example |
|--------|--------------------------|---------|
| Date range | `--jq 'select(.createdAt >= "{{DATE}}")'` | Last 30 days, Q1 2025 |
| Status | `--status=completed` + jq `.conclusion` | success, failure, cancelled |
| Environment | Cross-reference with deployments API | production, staging |
| Branch | `--branch={{BRANCH}}` | main, release/* |
| Actor (deployer) | jq `.actor.login` | specific team member |

### 3. Enrich with Release Data

Cross-reference with GitHub Releases/tags and deployment environments.

```bash
# List GitHub Releases
gh release list --limit={{LIMIT}} --json tagName,name,publishedAt,isDraft,isPrerelease,author

# Get release details for a specific tag
gh release view {{TAG}} --json tagName,name,body,publishedAt,author,assets

# List tags
gh api repos/{{OWNER}}/{{REPO}}/tags --jq '.[0:{{LIMIT}}] | .[] | {name, sha: .commit.sha}'

# Get deployments for production environment
gh api repos/{{OWNER}}/{{REPO}}/deployments \
  --jq '[.[] | select(.environment == "production")] | .[0:{{LIMIT}}] | .[] | {id, environment, sha, ref, created_at, creator: .creator.login}'

# Get deployment status
gh api repos/{{OWNER}}/{{REPO}}/deployments/{{DEPLOYMENT_ID}}/statuses \
  --jq '.[0] | {state, description, created_at, environment}'
```

**Cross-referencing strategy:**

1. Start with workflow runs (most reliable source of truth)
2. Match runs to releases by commit SHA
3. Match runs to deployments by SHA and timestamp
4. Extract version from: release tag > commit message > workflow run title

```bash
# Extract version from run title
gh run list --workflow={{WORKFLOW_FILE}} --status=completed --limit=50 \
  --json displayTitle,createdAt,conclusion,headSha,actor \
  --jq '.[] | {title: .displayTitle, version: (.displayTitle | capture("v?(?<ver>[0-9]+\\.[0-9]+\\.[0-9]+[^ ]*)") // {ver: "unknown"}).ver, date: .createdAt, status: .conclusion, sha: .headSha[:7], deployer: .actor.login}'
```

### 4. Format the Release Log

Generate the markdown report.

**Full format** (for shorter periods or detailed reports):

```markdown
# Production Release Log

**Repository**: {{OWNER}}/{{REPO}}
**Period**: {{START_DATE}} to {{END_DATE}}
**Deployment workflow**: {{WORKFLOW_NAME}}
**Generated**: {{TIMESTAMP}}

## Releases

| # | Date | Version | Environment | Deployer | Status | Duration | Commit | Notes |
|---|------|---------|-------------|----------|--------|----------|--------|-------|
| 1 | {{YYYY-MM-DD HH:MM}} | {{VERSION}} | {{ENV}} | @{{ACTOR}} | ✅ success | {{Xm Ys}} | {{SHA_SHORT}} | {{RELEASE_TITLE_OR_NOTES}} |
| 2 | {{YYYY-MM-DD HH:MM}} | {{VERSION}} | {{ENV}} | @{{ACTOR}} | ❌ failure | {{Xm Ys}} | {{SHA_SHORT}} | {{FAILURE_REASON}} |
```

**Compact format** (for longer periods):

```markdown
| Date | Version | Status | Deployer | Commit |
|------|---------|--------|----------|--------|
| {{YYYY-MM-DD}} | {{VERSION}} | ✅ | @{{ACTOR}} | {{SHA_SHORT}} |
```

**Status icons mapping:**

| Conclusion | Icon | Meaning |
|-----------|------|---------|
| `success` | ✅ | Deployment completed successfully |
| `failure` | ❌ | Deployment failed |
| `cancelled` | ⚪ | Deployment was cancelled |
| `skipped` | ⏭️ | Deployment was skipped |
| `timed_out` | ⏰ | Deployment timed out |

### 5. Calculate Summary Statistics

```markdown
## Summary Statistics

**Period**: {{START_DATE}} to {{END_DATE}} ({{TOTAL_DAYS}} days)

| Metric | Value |
|--------|-------|
| Total deployments | {{TOTAL}} |
| Successful | {{SUCCESS_COUNT}} ({{SUCCESS_PCT}}%) |
| Failed | {{FAILURE_COUNT}} ({{FAILURE_PCT}}%) |
| Cancelled | {{CANCELLED_COUNT}} |
| Unique deployers | {{DEPLOYER_COUNT}} |
| Average duration | {{AVG_DURATION}} |
| Longest deployment | {{MAX_DURATION}} ({{MAX_DURATION_VERSION}}) |
| Shortest deployment | {{MIN_DURATION}} ({{MIN_DURATION_VERSION}}) |

### Deployment Frequency

| Period | Deploys | Frequency |
|--------|---------|-----------|
| This week | {{COUNT}} | {{X}} per day |
| This month | {{COUNT}} | {{X}} per week |
| This quarter | {{COUNT}} | {{X}} per week |
| Full period | {{TOTAL}} | {{X}} per week |

### DORA Deployment Frequency Rating

| Rating | Criteria | Your Status |
|--------|----------|-------------|
| 🏆 Elite | Multiple deploys per day | {{✅/❌}} |
| 🥇 High | Between once per day and once per week | {{✅/❌}} |
| 🥈 Medium | Between once per week and once per month | {{✅/❌}} |
| 🥉 Low | Less than once per month | {{✅/❌}} |

**Your deployment frequency**: **{{RATING}}** — {{X.X}} deploys per week average
```

---

## DORA Metrics Integration

This skill directly calculates **Deployment Frequency** and **Change Failure Rate**, and provides partial data for the remaining two DORA metrics.

| DORA Metric | This Skill Provides | Additional Data Needed |
|-------------|--------------------|-----------------------|
| **Deployment Frequency** | ✅ Directly calculated | — |
| **Lead Time for Changes** | ⚠️ Partial — commit SHA available | First commit timestamp for each release |
| **Change Failure Rate** | ✅ Calculated from success/failure | Confirm failed runs = failed deployments |
| **Mean Time to Recovery** | ⚠️ Partial — failure → next success gap | Need incident correlation — use incident reports from `sdlc-post-mortem` in `{{DOCS_ROOT}}/incident-reports/` |

**Lead time calculation:**

```bash
gh api repos/{{OWNER}}/{{REPO}}/compare/{{PREV_TAG}}...{{CURRENT_TAG}} \
  --jq '.commits | sort_by(.commit.committer.date) | .[0].commit.committer.date'
```

**Change failure rate:**

```bash
echo "Change Failure Rate: $(echo "scale=1; {{FAILURE_COUNT}} * 100 / {{TOTAL}}" | bc)%"
```

---

## Deployer Activity

Track who is deploying and how often.

```markdown
### Deployer Activity

| Deployer | Deployments | Success Rate | Last Deploy |
|----------|------------|--------------|-------------|
| @{{ACTOR}} | {{COUNT}} | {{PCT}}% | {{DATE}} |
```

```bash
gh run list --workflow={{WORKFLOW_FILE}} --status=completed --limit=200 \
  --json actor,conclusion,createdAt \
  --jq 'group_by(.actor.login) | .[] | {deployer: .[0].actor.login, total: length, successes: [.[] | select(.conclusion == "success")] | length, last: (sort_by(.createdAt) | last.createdAt)}'
```

---

## Example Output

Below is a fabricated but realistic example showing production releases for Q1 2025.

```markdown
# Production Release Log

**Repository**: acme-corp/web-platform
**Period**: 2025-01-01 to 2025-03-31
**Deployment workflow**: deploy-production.yml
**Generated**: 2025-04-01T09:15:00Z

## Releases

| # | Date | Version | Environment | Deployer | Status | Duration | Commit | Notes |
|---|------|---------|-------------|----------|--------|----------|--------|-------|
| 1 | 2025-01-08 14:32 | 2.14.0 | production | @alice | ✅ success | 8m 12s | a3f7c21 | Q1 kickoff release |
| 2 | 2025-01-22 10:05 | 2.14.1 | production | @bob | ✅ success | 7m 45s | e91b3d4 | Hotfix: payment timeout |
| 3 | 2025-02-03 16:20 | 2.15.0 | production | @alice | ❌ failure | 4m 33s | 1c8e5a2 | DB migration failed |
| 4 | 2025-02-03 17:45 | 2.15.0 | production | @alice | ✅ success | 9m 01s | 1c8e5a2 | Re-deploy after migration fix |
| 5 | 2025-02-14 11:30 | 2.15.1 | production | @carol | ✅ success | 7m 58s | b42d0f7 | Auth module update |
| 6 | 2025-02-26 09:15 | 2.16.0 | production | @bob | ✅ success | 8m 22s | 5fa19e3 | New dashboard feature |
| 7 | 2025-03-05 15:00 | 2.16.1 | production | @alice | ✅ success | 7m 30s | 9d2c8b1 | Performance improvements |
| 8 | 2025-03-12 13:45 | 2.17.0 | production | @carol | ❌ failure | 3m 15s | 7e4a6f0 | Health check timeout |
| 9 | 2025-03-12 14:30 | 2.17.0 | production | @carol | ✅ success | 8m 44s | 7e4a6f0 | Re-deploy with extended timeout |
| 10 | 2025-03-27 10:00 | 2.17.1 | production | @bob | ✅ success | 7m 55s | 3b1d9c5 | End-of-quarter bugfixes |

## Summary Statistics

**Period**: 2025-01-01 to 2025-03-31 (90 days)

| Metric | Value |
|--------|-------|
| Total deployments | 10 |
| Successful | 8 (80%) |
| Failed | 2 (20%) |
| Cancelled | 0 |
| Unique deployers | 3 |
| Average duration | 7m 18s |
| Longest deployment | 9m 01s (2.15.0) |
| Shortest deployment | 3m 15s (2.17.0) |

### Deployment Frequency

| Period | Deploys | Frequency |
|--------|---------|-----------|
| March 2025 | 4 | 1.0 per week |
| February 2025 | 3 | 0.75 per week |
| January 2025 | 2 | 0.5 per week |
| Full period | 10 | 0.78 per week |

### DORA Deployment Frequency Rating

| Rating | Criteria | Your Status |
|--------|----------|-------------|
| 🏆 Elite | Multiple deploys per day | ❌ |
| 🥇 High | Between once per day and once per week | ❌ |
| 🥈 Medium | Between once per week and once per month | ✅ |
| 🥉 Low | Less than once per month | ❌ |

**Your deployment frequency**: **Medium** — 0.78 deploys per week average

### Deployer Activity

| Deployer | Deployments | Success Rate | Last Deploy |
|----------|------------|--------------|-------------|
| @alice | 4 | 75% | 2025-03-05 |
| @bob | 3 | 100% | 2025-03-27 |
| @carol | 3 | 67% | 2025-03-12 |
```

---

## Advanced: Multi-Environment Tracking

For repositories that deploy through multiple environments (e.g., staging → production), track the promotion pipeline.

```bash
gh api repos/{{OWNER}}/{{REPO}}/deployments \
  --jq 'group_by(.environment) | .[] | {environment: .[0].environment, count: length, latest: (sort_by(.created_at) | last.created_at)}'
```

Compare environment deployment counts to identify bottlenecks:

```markdown
| Environment | Deployments | Latest |
|-------------|------------|--------|
| staging | {{COUNT}} | {{DATE}} |
| production | {{COUNT}} | {{DATE}} |
| **Staging → Prod ratio** | **{{RATIO}}:1** | |
```

---

## Best Practices

**DO:**
- Run this report at the end of each sprint or release cycle
- Cross-reference with incident timelines to correlate failures with outages
- Track deployment frequency trends quarter-over-quarter
- Include in sprint reviews and stakeholder reports
- Use DORA frequency rating as a conversation starter, not a KPI target
- Deduplicate re-runs of the same commit SHA when counting unique releases

**DON'T:**
- Count re-runs of failed deployments as separate releases — deduplicate by commit SHA
- Include non-production workflows unless explicitly asked
- Treat deployment frequency in isolation — high frequency + high failure rate is worse
- Use data to evaluate individual deployer performance — it's a team metric
- Assume workflow run = deployment — some workflows have deploy + test + verify steps
