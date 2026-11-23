---
name: sdlc-it-technology-minor-evaluate
description: "Evaluate a minor technology choice (library, framework, tool, or service) against project requirements, team capabilities, and ecosystem maturity. Use when assessing whether to adopt a specific technology for a bounded purpose — not a major platform decision (use ADRs for those). Triggers on mentions of evaluate technology, library comparison, tool assessment, technology choice, or tech evaluation. DO NOT USE FOR: major platform or language decisions — use ADRs for those; lifecycle ring placement — use sdlc-it-technology-lifecycle-status after evaluation."
---

# Minor Technology Evaluation

Evaluate bounded technology choices — a library, tool, framework, or service — by gathering ecosystem data, scoring against a criteria matrix, and producing a structured recommendation. This skill is for "minor" choices: selecting a logging library, choosing between two HTTP clients, picking a date picker component, or comparing cloud service variants. For platform-level decisions (switching languages, choosing between monolith and microservices), use the `sdlc-architecture-decision-records` skill instead.

## Output location

The result is normally returned in chat. If the user asks to save the evaluation as a file, write it under `{{DOCS_ROOT}}/technology-evaluations/` (one kebab-case markdown file per evaluation). Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``); trim any trailing slash and never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`, e.g. `decisions`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

## Scope Boundary

| Decision Type | Example | Use This Skill? | Use Instead |
|--------------|---------|-----------------|-------------|
| Library / package choice | "lodash vs ramda for utility functions" | ✅ Yes | — |
| Tool selection | "ESLint vs Biome for linting" | ✅ Yes | — |
| Framework for bounded use | "Handlebars vs EJS for email templates" | ✅ Yes | — |
| Cloud service component | "Azure Service Bus vs Storage Queue" | ✅ Yes | — |
| Major platform decision | "Move from .NET to Go" | ❌ No | `sdlc-architecture-decision-records` |
| Lifecycle ring placement | "Should we adopt TypeScript?" | ❌ No | `sdlc-it-technology-lifecycle-status` |
| Solution-wide architecture | "Monolith vs microservices" | ❌ No | `sdlc-architecture-decision-records` |

**Escalation rule**: If the evaluation reveals the choice has broad architectural implications (affects >3 teams, requires infrastructure changes, or has >12 month lock-in), recommend creating a full ADR instead and note this in the output.

## Workflow

1. **Identify Candidates** — Clarify the problem being solved, gather 2–3 candidate technologies.
2. **Gather Ecosystem Data** — Use CLI commands and APIs to collect quantitative data for each candidate.
3. **Evaluate Against Criteria Matrix** — Score each candidate on 8 criteria using the matrix.
4. **Compare Side-by-Side** — Fill in the comparison table template.
5. **Recommend** — State the recommendation with rationale, confidence level, and any caveats.
6. **Output** — Return the evaluation in chat. If the user wants it persisted, save it under `{{DOCS_ROOT}}/technology-evaluations/` (see Output location) and optionally feed into tech radar or ADR.

## Step 1: Identify Candidates

Ask the user:

- What specific need does this technology address?
- What language/platform is the project using?
- Are there existing technologies in the stack that partially solve this?
- What are the non-negotiable requirements (license, bundle size, etc.)?

Gather 2–3 candidate technologies before proceeding to data gathering.

Before scoring, check the governance artifacts that already exist:

- **ADRs** (`{{DOCS_ROOT}}/architecture-decision-records/`): a candidate that conflicts with an accepted ADR should be flagged, not silently recommended.
- **Current stack**: prefer extending an existing dependency over adding a second one that solves the same problem.

## Step 2: Data Gathering Commands

Use the commands below to collect quantitative data for each candidate. Replace `{{CANDIDATE}}`, `{{OWNER}}`, and `{{REPO}}` with actual values.

### npm / Node.js Ecosystem

```bash
# Package metadata (version, license, dependencies, maintainers)
npm view {{CANDIDATE}} --json | jq '{name, version, license, dependencies: (.dependencies // {} | keys | length), maintainers: (.maintainers | length), lastPublish: .time[.version]}'

# Weekly downloads (popularity proxy)
curl -s "https://api.npmjs.org/downloads/point/last-week/{{CANDIDATE}}" | jq '.downloads'

# Download trend (last 6 months, monthly)
curl -s "https://api.npmjs.org/downloads/range/last-6-months/{{CANDIDATE}}" | jq '[.downloads | group_by(.day[:7])[] | {month: .[0].day[:7], total: [.[].downloads] | add}]'

# Bundle size (via bundlephobia API)
curl -s "https://bundlephobia.com/api/size?package={{CANDIDATE}}&record=true" | jq '{size: .size, gzip: .gzip, dependencyCount: .dependencyCount}'
```

### GitHub Repository Data

```bash
# Stars, forks, open issues, license, last push
gh api repos/{{OWNER}}/{{REPO}} --jq '{stars: .stargazers_count, forks: .forks_count, open_issues: .open_issues_count, license: .license.spdx_id, last_push: .pushed_at, archived: .archived}'

# Release frequency (last 10 releases with dates)
gh api repos/{{OWNER}}/{{REPO}}/releases --jq '.[0:10] | .[] | {tag: .tag_name, date: .published_at}'

# Commit frequency (commits in last 90 days)
since=$(date -u -d '90 days ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -v-90d +%Y-%m-%dT%H:%M:%SZ)
gh api "repos/{{OWNER}}/{{REPO}}/commits?since=${since}&per_page=1" --include 2>&1 | tr -d '\r' | sed -n 's/.*[?&]page=\([0-9][0-9]*\)>; rel="last".*/\1/p' | tail -n1

# Issue response time (median time to first response on last 20 issues)
gh api "repos/{{OWNER}}/{{REPO}}/issues?state=all&per_page=20&sort=created&direction=desc" --jq '.[].number' | head -5
# Then for each: gh api repos/{{OWNER}}/{{REPO}}/issues/{{NUMBER}}/comments --jq '.[0].created_at'
```

### Security

```bash
# Known vulnerabilities via npm audit (for JS packages)
npm audit --json 2>/dev/null | jq '.vulnerabilities["{{CANDIDATE}}"]'

# GitHub security advisories
gh api graphql -f query='{ securityVulnerabilities(ecosystem: NPM, package: "{{CANDIDATE}}", first: 5) { nodes { advisory { summary severity publishedAt } } } }'

# For Python packages
pip-audit --requirement=<(echo "{{CANDIDATE}}") --format=json 2>/dev/null
```

### Python Ecosystem (PyPI)

```bash
# Package metadata
curl -s "https://pypi.org/pypi/{{CANDIDATE}}/json" | jq '{name: .info.name, version: .info.version, license: .info.license, requires_python: .info.requires_python, last_release: .releases | keys | last}'

# Download stats (last month)
curl -s "https://pypistats.org/api/packages/{{CANDIDATE}}/recent" | jq '.data.last_month'
```

### .NET Ecosystem (NuGet)

```bash
# Package metadata and download count
curl -s "https://api.nuget.org/v3/registration5-gz-semver2/{{CANDIDATE_LOWERCASE}}/index.json" | gunzip | jq '.items[-1].items[-1].catalogEntry | {version, listed, published}'

# Total downloads
curl -s "https://azuresearch-usnc.nuget.org/query?q=packageid:{{CANDIDATE_LOWERCASE}}&prerelease=true" | jq '.data[0].totalDownloads'
```

## Step 3: Evaluation Criteria Matrix

Score each candidate on the following 8 criteria:

| # | Criterion | What to Measure | 🟢 Good | 🟡 Acceptable | 🔴 Concern |
|---|-----------|----------------|---------|---------------|------------|
| 1 | **Ecosystem maturity** | npm weekly downloads, GitHub stars, age (first release date), number of dependents | >100k downloads/wk, >5k stars, >3yr old | 10k–100k downloads/wk, 1k–5k stars, 1–3yr | <10k downloads/wk, <1k stars, <1yr |
| 2 | **Maintenance health** | Last commit <30d, release in last 6mo, >1 active maintainer, issue response <7d median | All met | Most met | Last commit >6mo or single inactive maintainer |
| 3 | **License compatibility** | SPDX license ID, compatibility with project license | MIT, Apache-2.0, BSD | ISC, MPL-2.0, LGPL | GPL, AGPL, SSPL, or no license |
| 4 | **Bundle size / footprint** | Minified + gzipped size, dependency count, tree-shakeable | <20KB gzip, <5 deps, tree-shakeable | 20–100KB gzip, 5–15 deps | >100KB gzip or >15 transitive deps |
| 5 | **Documentation quality** | Official docs site, API reference completeness, getting-started guide, examples | Comprehensive docs, many examples | Basic docs, some examples | README-only or outdated docs |
| 6 | **Community & support** | StackOverflow questions, GitHub Discussions activity, Discord/Slack community | Active community, many SO answers | Some community presence | Minimal community, few answers |
| 7 | **Security track record** | Known CVEs, time-to-patch for past vulnerabilities, security advisories | No recent CVEs, fast patching | Few CVEs, patched within 30d | Unpatched CVEs or recurring vulnerabilities |
| 8 | **Team familiarity** | Team members with experience, learning curve assessment, similarity to known tools | Team has used it before | Similar to known tools, low learning curve | Entirely new paradigm, steep learning curve |

### Scoring

Rate each criterion: 🟢 (2 points) / 🟡 (1 point) / 🔴 (0 points). Maximum score: 16.

| Total Score | Recommendation |
|-------------|----------------|
| 13–16 | Strong candidate — recommend adoption |
| 9–12 | Acceptable — adopt with noted caveats |
| 5–8 | Weak — consider alternatives or mitigations |
| 0–4 | Not recommended — significant risks |

## Step 4: Comparison Table Template

```markdown
## Technology Comparison: {{USE_CASE}}

**Date**: {{DATE}}
**Evaluated by**: AI-assisted analysis
**Context**: {{PROJECT_NAME}} — {{BRIEF_DESCRIPTION_OF_NEED}}

### Candidates

| Criterion | {{CANDIDATE_A}} | {{CANDIDATE_B}} | {{CANDIDATE_C}} |
|-----------|-----------------|-----------------|-----------------|
| **Version** | {{VERSION}} | {{VERSION}} | {{VERSION}} |
| **License** | {{LICENSE}} | {{LICENSE}} | {{LICENSE}} |
| **Ecosystem maturity** | {{RATING + DATA}} | {{RATING + DATA}} | {{RATING + DATA}} |
| **Maintenance health** | {{RATING + DATA}} | {{RATING + DATA}} | {{RATING + DATA}} |
| **License compatibility** | {{RATING}} | {{RATING}} | {{RATING}} |
| **Bundle size / footprint** | {{SIZE}} {{RATING}} | {{SIZE}} {{RATING}} | {{SIZE}} {{RATING}} |
| **Documentation quality** | {{RATING + NOTES}} | {{RATING + NOTES}} | {{RATING + NOTES}} |
| **Community & support** | {{RATING + DATA}} | {{RATING + DATA}} | {{RATING + DATA}} |
| **Security track record** | {{RATING + DATA}} | {{RATING + DATA}} | {{RATING + DATA}} |
| **Team familiarity** | {{RATING + NOTES}} | {{RATING + NOTES}} | {{RATING + NOTES}} |
| **Total score** | {{X}}/16 | {{X}}/16 | {{X}}/16 |
```

## Step 5: Decision Output Template

```markdown
### Recommendation

**Choice**: {{RECOMMENDED_CANDIDATE}}
**Confidence**: {{High / Medium / Low}}
**Score**: {{X}}/16

### Rationale
{{2-3 paragraphs explaining why this candidate was selected, key differentiators, and any trade-offs accepted}}

### Caveats & Risks
- {{CAVEAT_1}}
- {{CAVEAT_2}}

### Migration / Adoption Notes
- Installation: `{{INSTALL_COMMAND}}`
- Key configuration: {{NOTES}}
- Estimated integration effort: {{HOURS/DAYS}}

### Escalation Check
- [ ] Affects more than 3 teams → Consider ADR
- [ ] Requires infrastructure changes → Consider ADR
- [ ] Lock-in period exceeds 12 months → Consider ADR
- [ ] Significant cost implications → Include a cost estimate and consider an ADR

### Next Steps
- [ ] Add to tech radar as "trial" or "assess" (use `sdlc-it-technology-lifecycle-status` skill)
- [ ] Create spike/proof-of-concept if confidence is Medium or Low
- [ ] Document decision in ADR if escalation checks triggered (use `sdlc-architecture-decision-records` skill)
```

## Best Practices

**DO:**

- Compare at least 2 candidates — even if one seems obvious, the comparison validates the choice
- Weight criteria by project context — bundle size matters more for frontend, license matters more for commercial products
- Check the dependency tree, not just the direct package — a small library with 50 transitive deps carries hidden risk
- Re-evaluate when major versions are released or when project requirements change
- Link the evaluation output to the relevant tech radar entry or ADR

**DON'T:**

- Use GitHub stars as the sole indicator — stars ≠ quality; cross-reference with downloads, maintenance, and community activity
- Ignore license implications — LGPL/GPL can have significant impact on commercial or proprietary projects
- Skip the team familiarity assessment — the "best" library is useless if nobody on the team can maintain it
- Evaluate in isolation — consider what's already in the stack (two state management libraries is worse than one adequate one)
- Treat the score as absolute — the matrix is a guide, not a formula; override the score when context warrants it
