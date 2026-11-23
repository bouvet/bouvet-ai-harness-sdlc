---
name: sdlc-github-repo-compliance-check
description: "Audit a GitHub repository's configuration against organizational security and governance baselines — branch protection, rulesets, required reviews, secret scanning, Dependabot, access controls, and required files. USE FOR: repo compliance, repository audit, branch protection check, GitHub security, repo governance, security baseline, onboarding repo check, compliance scan, repo health check, CODEOWNERS check, secret scanning check, Dependabot check, check repo settings, repository security review, is my repo compliant, verify repo configuration, new repo setup verification, GitHub best practices check, compliance report, compliance audit trail. DO NOT USE FOR: threat modelling or STRIDE analysis (use sdlc-threat-modelling skill), application code vulnerability scanning, fixing CVEs in dependencies, writing security policies from scratch."
---

# GitHub Repository Compliance Check

Audit a GitHub repository against security and governance baselines. Walk through each compliance area, flag gaps, and suggest concrete remediation steps.

## Workflow

1. **Identify the target** — determine the `{{OWNER}}/{{REPO}}` from the user's request or current context. Confirm the default branch name (usually `main`).
2. **Identify the baseline** — determine which standard, policy, or organizational baseline applies. Look for existing compliance documentation in the repository or organization (previous compliance reports, a security policy, or governance docs) and use its thresholds for `{{MIN_REVIEWERS}}` and `{{MAX_ADMINS}}`. If none exists, use this skill's checks as the baseline and say so in the report.
3. **Check branch protection** — verify merge rules protect the default branch from unreviewed or broken changes.
4. **Check security features** — confirm secret scanning, Dependabot, and vulnerability alerts are active.
5. **Check required files** — look for governance files (`CODEOWNERS`, `LICENSE`, `SECURITY.md`, etc.).
6. **Check access controls** — review who has admin/write access and how it's granted.
7. **Generate report** — summarize findings as a compliance report with pass/fail per category and remediation for each failure.
8. **Record the audit trail** (when requested) — save the report so compliance status can be tracked over time (see Output location).

## Output location

The report is normally returned in chat. If the user asks to keep an audit trail, write it to `{{DOCS_ROOT}}/compliance/YYYY-MM-DD-{{REPO}}-repo-compliance.md`; one file per audit run. Do not overwrite earlier reports, because they are the audit trail. Resolve `{{DOCS_ROOT}}` from the `## Bouvet-AI-Harness config` section of `copilot-instructions.md` or `AGENTS.md` (line `` `{{DOCS_ROOT}}:<path>` ``, e.g. `` `{{DOCS_ROOT}}:docs` ``); trim any trailing slash and never create a literal `{{DOCS_ROOT}}` folder. If that section or the docs root value is missing, ask the user for the root (default `docs`), add the section to `copilot-instructions.md` (or `AGENTS.md`), then proceed.

## Tools

These checks use the `gh` CLI. If the GitHub MCP server is available, you can also use its API tools (e.g., `get_repository`, `list_branches`) as an alternative — both approaches return the same data.

Most commands require at least read access to the repository. Access-control and some security-settings commands require admin access — note this to the user if commands return 403 errors.

---

## 1. Branch Protection

Unprotected default branches allow anyone with write access to push directly, bypassing code review, status checks, and audit trails. Branch protection (or the newer repository rulesets) are the primary mechanism to enforce peer review and CI gates.

### Check commands

```bash
# Classic branch protection rules
gh api repos/{{OWNER}}/{{REPO}}/branches/{{DEFAULT_BRANCH}}/protection \
  --jq '{
    required_reviews: .required_pull_request_reviews.required_approving_review_count,
    dismiss_stale: .required_pull_request_reviews.dismiss_stale_reviews,
    require_codeowners: .required_pull_request_reviews.require_code_owner_reviews,
    status_checks_strict: .required_status_checks.strict,
    enforce_admins: .enforce_admins.enabled,
    linear_history: .required_linear_history.enabled
  }'

# Modern rulesets (GitHub's replacement for classic branch protection)
gh api repos/{{OWNER}}/{{REPO}}/rulesets --jq '.[].name'
```

If the repo uses rulesets instead of classic branch protection, the first command may return 404 — that's expected. Check rulesets for the equivalent settings.

### What to verify

| Check | Why it matters |
|-------|---------------|
| PR reviews ≥ {{MIN_REVIEWERS}} | Ensures at least one other person sees every change — catches bugs and prevents unauthorized modifications |
| Dismiss stale reviews on new pushes | Prevents approval on an old version from carrying over when new code is pushed |
| CODEOWNERS review required | Guarantees domain experts review changes to the areas they own |
| Status checks must pass | Blocks merging code that fails CI (tests, lint, build) |
| Rules apply to admins | Without this, admins can bypass all protections — defeats the purpose |
| Force push disabled | Force pushes rewrite history, which can hide malicious commits and break audit trails |
| Branch deletion blocked | Deleting the default branch is catastrophic and almost never intentional |

### Remediation

```bash
# Enable branch protection with sensible defaults
gh api repos/{{OWNER}}/{{REPO}}/branches/{{DEFAULT_BRANCH}}/protection \
  -X PUT -f required_pull_request_reviews='{"required_approving_review_count":1,"dismiss_stale_reviews":true,"require_code_owner_reviews":true}' \
  -f required_status_checks='{"strict":true,"contexts":[]}' \
  -f enforce_admins=true \
  -f restrictions=null
```

---

## 2. Security Features

GitHub provides built-in security tooling that catches leaked secrets, vulnerable dependencies, and known CVEs before they reach production. These features are free for public repos and included in GitHub Advanced Security for private repos — there's rarely a reason not to enable them.

### Check commands

```bash
# Repository settings (visibility + vulnerability alerts)
gh api repos/{{OWNER}}/{{REPO}} \
  --jq '{private: .private, vulnerability_alerts: .has_vulnerability_alerts, default_branch: .default_branch}'

# Secret scanning — a 200 response means it's enabled (even if 0 alerts)
gh api repos/{{OWNER}}/{{REPO}}/secret-scanning/alerts -q 'length' 2>/dev/null \
  && echo "Secret scanning: enabled" || echo "Secret scanning: disabled or no access"

# Dependabot alerts
gh api repos/{{OWNER}}/{{REPO}}/dependabot/alerts -q 'length' 2>/dev/null \
  && echo "Dependabot alerts: enabled" || echo "Dependabot alerts: disabled or no access"
```

### What to verify

| Check | Why it matters |
|-------|---------------|
| Secret scanning enabled | Detects accidentally committed API keys, tokens, and credentials — the #1 cause of breaches from public repos |
| Push protection enabled | Blocks the commit *before* the secret lands in history, which is far easier than rotating after the fact |
| Dependabot alerts enabled | Flags known vulnerabilities in dependencies so they can be patched before exploitation |
| Dependabot security updates enabled | Automatically opens PRs to update vulnerable dependencies — reduces time-to-patch |
| Vulnerability alerts enabled | Provides the underlying alerting that Dependabot and code scanning depend on |

### Remediation

```bash
# Enable vulnerability alerts
gh api repos/{{OWNER}}/{{REPO}}/vulnerability-alerts -X PUT

# Enable Dependabot security updates (requires vulnerability alerts)
gh api repos/{{OWNER}}/{{REPO}}/automated-security-fixes -X PUT

# Secret scanning is enabled at the org level or via the repo settings UI
# For org-wide: gh api orgs/{{OWNER}}/repos -X PATCH --field security_and_analysis='{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}'
```

---

## 3. Required Files

Governance files make a repository self-documenting. Without them, new contributors don't know who owns what, how to report vulnerabilities, or what license applies. Missing files signal an immature or abandoned repository.

### Check command

```bash
for file in CODEOWNERS .github/CODEOWNERS LICENSE LICENSE.md SECURITY.md .github/SECURITY.md README.md .github/PULL_REQUEST_TEMPLATE.md CONTRIBUTING.md; do
  gh api "repos/{{OWNER}}/{{REPO}}/contents/$file" --silent 2>/dev/null \
    && echo "✅ $file" || echo "❌ $file"
done
```

### What to verify

| File | Why it matters |
|------|---------------|
| `CODEOWNERS` | Routes PR reviews to the right people automatically — prevents changes slipping through without domain expertise |
| `LICENSE` | Without a license, the code is "all rights reserved" by default — others can't legally use or contribute |
| `SECURITY.md` | Tells vulnerability reporters how to disclose responsibly instead of opening a public issue |
| `README.md` | The front door — without it, nobody knows what the repository is or how to use it |
| `.github/PULL_REQUEST_TEMPLATE.md` | Guides contributors to include context, testing notes, and linked issues — improves review quality |
| `CONTRIBUTING.md` | Sets expectations for contribution workflow, coding standards, and the review process |

---

## 4. Access Controls

Overly broad access is one of the most common compliance failures. Every person with write or admin access is a potential vector for accidental or malicious changes. The principle of least privilege applies: grant the minimum access needed, prefer team-based assignments over individual grants, and keep admin count low.

### Check commands

```bash
# List collaborators and their permission levels
gh api repos/{{OWNER}}/{{REPO}}/collaborators \
  --paginate --jq '.[] | "\(.login): \(.role_name)"'

# List teams with access
gh api repos/{{OWNER}}/{{REPO}}/teams \
  --paginate --jq '.[] | "\(.name): \(.permission)"'
```

### What to verify

| Check | Why it matters |
|-------|---------------|
| Admin count ≤ {{MAX_ADMINS}} | Every admin can disable protections, delete the repo, or change settings — keep this list short and intentional |
| Write access via teams | Team-based access is auditable and scales with org changes; individual grants become orphaned when people move on |
| No unexpected outside collaborators | External users with write access bypass org-level controls and may not be covered by your security policies |
| Service accounts use fine-grained tokens | Classic PATs grant broad access across all repos; fine-grained tokens scope to specific repos and permissions |

### Remediation

```bash
# Remove an individual collaborator (replace with team membership)
gh api repos/{{OWNER}}/{{REPO}}/collaborators/{{USERNAME}} -X DELETE

# Add a team with specific permission
gh api orgs/{{OWNER}}/teams/{{TEAM_SLUG}}/repos/{{OWNER}}/{{REPO}} \
  -X PUT -f permission=push
```

---

## 5. CI/CD & Automation

Verify that CI runs on PRs targeting the default branch, that tests and linting execute as part of the pipeline, that GitHub Actions permissions are scoped to approved actions only, and that secrets are stored in GitHub Secrets — never hardcoded in workflow files.

```bash
# List workflow files
gh api repos/{{OWNER}}/{{REPO}}/actions/workflows --jq '.workflows[] | "\(.name): \(.state)"'

# Check Actions permissions
gh api repos/{{OWNER}}/{{REPO}}/actions/permissions \
  --jq '{enabled: .enabled, allowed_actions: .allowed_actions}'
```

---

## Compliance Report

After running all checks, generate a report following this structure:

```markdown
# Repository Compliance Report

**Repository**: {{OWNER}}/{{REPO}}
**Date**: {{DATE}}
**Baseline**: {{STANDARD_OR_POLICY_USED — or "sdlc-github-repo-compliance-check default checks"}}
**Overall Status**: Compliant | Non-Compliant | Partially Compliant

## Summary

| Category | Pass | Fail | N/A |
|----------|------|------|-----|
| Branch Protection | | | |
| Security Features | | | |
| Required Files | | | |
| Access Controls | | | |
| CI/CD | | | |

## Non-Compliant Items

| # | Category | Check | Level | Finding | Remediation | Priority | Target date |
|---|----------|-------|-------|---------|-------------|----------|-------------|
| 1 | ... | ... | Required / Recommended | What is wrong | gh command or steps to fix | High / Medium / Low | YYYY-MM-DD |
```

Focus the report on actionable findings. Every failed check should include a specific remediation — a command, a link to the setting, or a step-by-step fix. Passing checks can be summarized briefly; the user cares most about what needs to change.

- **Level** separates hard requirements of the applicable baseline (`Required`) from best-practice recommendations (`Recommended`). Never present a recommendation as a mandatory requirement.
- **Priority** follows impact: branch protection and secret scanning gaps are usually `High`; missing governance files are usually `Medium` or `Low`. Propose a target date per finding so obligations can be tracked.

## Guidance

- When a check returns a 403 or 404, note the permission gap in the report rather than silently skipping it — the user needs to know what couldn't be verified.
- Org-level settings (e.g., default branch protection, secret scanning policies) can override repo-level settings. If repo-level checks look disabled but the org enforces them, note this distinction.
- For repositories being onboarded, prioritize branch protection and secret scanning first — these are the highest-impact controls and the easiest to enable.
- If the user asks to *fix* compliance issues (not just audit them), run the remediation commands after confirming with the user — some changes (like removing collaborators) are hard to reverse.
