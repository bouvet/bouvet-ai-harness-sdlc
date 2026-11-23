---
name: sdlc-bug-triage
description: "Triage bug reports by fetching issue details via `gh` CLI, classifying type, assessing severity and priority, searching for duplicates, performing light codebase analysis, then applying labels and posting a triage comment — all without closing or changing issue status. Supports both single-issue triage and batch processing of untriaged bugs. Use this skill whenever someone mentions triaging a bug, assessing bug severity, prioritizing an issue, classifying a defect, processing the bug backlog, reviewing untriaged issues, doing a bug sweep, or assessing whether a reported issue is a bug, expected behavior, or duplicate. Even if the user just says 'look at this bug', 'what priority should #42 be', or 'we have a bunch of untriaged bugs', this skill applies."
---

# Bug Triage

Fetch bug report details via `gh` CLI, classify, assess severity and priority, check for duplicates, scan the codebase for relevant context, then apply labels and post a structured triage comment — all in one workflow.

This skill supports two modes:
- **Single issue** — triage one bug by number
- **Batch** — sweep all open bugs that are missing triage labels

## Before You Start

### Check label taxonomy

Before triaging, discover what labels the repository already uses. Adapt to existing conventions rather than overriding them.

```bash
gh label list --search "severity"
gh label list --search "priority"
gh label list --search "bug"
```

If the repo lacks severity/priority labels, create them as a one-time setup:

```bash
# Severity labels
gh label create "severity:critical" --color "B60205" --description "System unusable, data loss, security vulnerability"
gh label create "severity:high"     --color "D93F0B" --description "Major feature broken, significant user impact"
gh label create "severity:medium"   --color "FBCA04" --description "Feature partially broken, workaround exists"
gh label create "severity:low"      --color "0E8A16" --description "Cosmetic, minor inconvenience, edge case"

# Priority labels
gh label create "priority:p1" --color "B60205" --description "Immediate — drop current work"
gh label create "priority:p2" --color "D93F0B" --description "Next planning cycle"
gh label create "priority:p3" --color "FBCA04" --description "Backlog — schedule when capacity allows"
gh label create "priority:p4" --color "0E8A16" --description "Low — fix opportunistically"
```

---

## Single Issue Triage

Use this when the user provides a specific issue number or URL.

### Step 1: Fetch the issue

Pull the full issue details including comments, which often contain crucial context — reproduction attempts, environment details, or workaround discoveries from other users.

```bash
gh issue view {{NUMBER}} --json number,title,body,author,labels,assignees,comments,createdAt,state,milestone
```

Read through the issue body and comments. Extract:
- **Steps to reproduce** — look for numbered steps, "when I do X" patterns
- **Expected vs actual behavior** — what should happen vs what does happen
- **Environment** — OS, browser, version, configuration mentioned anywhere
- **Error messages** — stack traces, error codes, log excerpts
- **Attachments** — screenshots, recordings, log files

### Step 2: Search for duplicates

Duplicate detection matters because it consolidates effort — two teams shouldn't independently investigate the same root cause. Search both open and closed issues using keywords from the bug title and body.

```bash
# Search open issues for similar problems
gh issue list --state open --search "{{KEYWORDS_FROM_TITLE_AND_BODY}}" \
  --json number,title,labels,createdAt --limit 10

# Search closed issues — the bug may have been fixed before or marked won't-fix
gh issue list --state closed --search "{{KEYWORDS_FROM_TITLE_AND_BODY}}" \
  --json number,title,labels,closedAt --limit 10
```

When evaluating potential duplicates, compare:
- The specific behavior described (not just similar-sounding titles)
- The component or area affected
- The environment and conditions

If a likely duplicate is found, note it in the triage comment with a link and your confidence level (likely duplicate / possibly related / same area but different issue). Do **not** close the issue — leave that decision to the team.

### Step 3: Classify

Work through this decision tree to determine what kind of report this actually is:

```
Is the reported behavior documented or by design?
├── YES → Expected Behavior — explain in triage comment
└── NO ↓

Did Step 2 find an existing issue describing the same problem?
├── YES → Likely Duplicate — link the original in triage comment
└── NO ↓

Is the reporter requesting new functionality rather than reporting broken behavior?
├── YES → Enhancement — note reclassification in triage comment
│         (draft the work item in the team's backlog tool, e.g. with sdlc-delivery-backlog-management for Azure DevOps)
└── NO ↓

Can the behavior be reproduced from the provided steps?
├── YES → Confirmed Bug — proceed to severity assessment
└── UNCLEAR → Request more info (steps, environment, logs) in triage comment
```

The classification drives the labeling in Step 6. A report classified as "Enhancement" gets a different label than "Confirmed Bug", and "Likely Duplicate" gets a cross-reference rather than a severity rating.

### Step 4: Assess severity and priority

**Severity** measures how bad the impact is. **Priority** combines severity with business context to determine urgency. They're separate because a medium-severity bug that blocks a key customer demo next week may be higher priority than a high-severity bug affecting an internal-only feature.

#### Severity

| Severity | Criteria | Examples |
|----------|----------|---------|
| **Critical** | System unusable, data loss, security vulnerability, no workaround | Production crash, data corruption, auth bypass |
| **High** | Major feature broken, significant user impact, workaround is painful | Cannot save records, search returns wrong results |
| **Medium** | Feature partially broken, workaround exists and is reasonable | Sorting broken on one column, slow page load |
| **Low** | Cosmetic, minor inconvenience, edge case | Typo in UI, alignment off by a few pixels |

#### Priority

| Factor | Higher Priority ← → Lower Priority |
|--------|--------------------------------------|
| **User impact** | Many users / key accounts → Few users / internal only |
| **Frequency** | Happens every time → Rare edge case |
| **Workaround** | None available → Easy workaround exists |
| **Business timing** | Near release / demo / audit → No deadline pressure |
| **Data risk** | Data loss or corruption possible → Display-only issue |

**Priority levels**:
- **P1 — Immediate**: Drop current work, fix now (critical severity, wide impact)
- **P2 — Next cycle**: Fix in the next planning cycle — the next sprint in Scrum, the next replenishment in Kanban (high severity or high business impact)
- **P3 — Backlog**: Schedule when capacity allows (medium severity, workaround exists)
- **P4 — Low**: Fix opportunistically (low severity, minimal impact)

### Step 5: Scan the codebase

A quick codebase search helps identify who should own the fix and how complex it might be. This isn't deep debugging — it's orientation.

Search the workspace for:
- **Error messages** quoted in the bug report — find where they're thrown
- **Component or feature names** mentioned — find the relevant modules
- **File paths** mentioned in stack traces — confirm they exist and check recent changes
- **API endpoints or URL paths** described — find the route handlers

Include relevant findings (file names, function names, recent changes) in the triage comment under "Codebase Notes". This gives the assigned developer a head start.

### Step 6: Apply labels

Apply triage labels based on the classification and assessment. Adapt label names to match the repository's existing taxonomy (discovered in "Before You Start").

```bash
# Classification label
gh issue edit {{NUMBER}} --add-label "bug"
# Or if reclassified:
# gh issue edit {{NUMBER}} --add-label "enhancement"
# gh issue edit {{NUMBER}} --add-label "duplicate"

# Severity label (for confirmed bugs)
gh issue edit {{NUMBER}} --add-label "severity:{{critical|high|medium|low}}"

# Priority label
gh issue edit {{NUMBER}} --add-label "priority:{{p1|p2|p3|p4}}"

# Area label (if the codebase scan identified a clear component)
gh issue edit {{NUMBER}} --add-label "area:{{COMPONENT}}"
```

### Step 7: Post the triage comment

Post a structured triage summary as a comment on the issue. This is the primary output — it records the triage decision, links related context, and gives the assignee a starting point.

```bash
gh issue comment {{NUMBER}} --body "$(cat <<'EOF'
## 🔍 Triage Summary

| Field | Value |
|-------|-------|
| **Classification** | {{Bug / Expected Behavior / Likely Duplicate / Enhancement / Needs Info}} |
| **Severity** | {{Critical / High / Medium / Low}} |
| **Priority** | {{P1 / P2 / P3 / P4}} |
| **Reproducible** | {{Always / Sometimes / Cannot reproduce / Not attempted}} |
| **Affected area** | {{COMPONENT_OR_FEATURE}} |

### Impact
- **Users affected**: {{SCOPE — all users / specific role / specific config}}
- **Workaround**: {{Description of workaround, or "None identified"}}
- **Data risk**: {{None / Read-only issue / Potential data loss}}

### Related Issues
{{LIST_OF_POTENTIAL_DUPLICATES_OR_RELATED_ISSUES_WITH_LINKS — or "No related issues found"}}

### Codebase Notes
{{RELEVANT_FILES_FUNCTIONS_AND_RECENT_CHANGES — or "No specific code identified"}}

### Recommendation
{{SUGGESTED_NEXT_STEPS — who should investigate, what to look at first, any questions to resolve}}

---
*Triaged on {{DATE}}*
EOF
)"
```

### Step 8: Assign (when owner is clear)

If the codebase scan or team knowledge points to a clear owner, assign them:

```bash
gh issue edit {{NUMBER}} --add-assignee {{USERNAME}}
```

If ownership is ambiguous, note the suggested owner in the triage comment and let the team decide.

---

## Batch Triage Mode

Use this to process a backlog of untriaged bugs. An issue is considered "untriaged" if it has a `bug` label but lacks both severity and priority labels — it hasn't been through the triage workflow yet.

### Step 1: Find untriaged bugs

```bash
# List open bugs, then filter for those missing severity/priority labels
gh issue list --label "bug" --state open \
  --json number,title,labels,createdAt,author \
  --jq '[.[] | select(
    (.labels | map(.name) | any(startswith("severity:")) | not) and
    (.labels | map(.name) | any(startswith("priority:")) | not)
  )] | sort_by(.createdAt)'
```

This returns bugs sorted oldest-first, so the longest-waiting reports get attention first.

### Step 2: Present the triage queue

Show the untriaged issues as a numbered list with age and reporter:

```markdown
## Untriaged Bugs ({{COUNT}} issues)

| # | Issue | Title | Age | Reporter |
|---|-------|-------|-----|----------|
| 1 | #{{N}} | {{TITLE}} | {{DAYS}} days | @{{AUTHOR}} |
| 2 | #{{N}} | {{TITLE}} | {{DAYS}} days | @{{AUTHOR}} |
```

### Step 3: Triage each issue

For each issue in the queue, run the **Single Issue Triage** workflow (Steps 1–8). In batch mode, keep the codebase scans brief — focus on classification, severity, and priority rather than deep code analysis.

After completing each issue, briefly summarize: `✅ #{{NUMBER}} — {{SEVERITY}}/{{PRIORITY}} — {{ONE_LINE_SUMMARY}}`

### Step 4: Batch summary

After processing all issues, summarize the triage session:

```markdown
## Batch Triage Summary — {{DATE}}

**Processed**: {{TOTAL}} issues
**Confirmed bugs**: {{COUNT}} ({{CRITICAL}} critical, {{HIGH}} high, {{MEDIUM}} medium, {{LOW}} low)
**Reclassified**: {{COUNT}} ({{ENHANCEMENT}} enhancements, {{DUPLICATE}} duplicates, {{EXPECTED}} expected behavior)
**Needs info**: {{COUNT}} (more details requested from reporter)
```

---

## Triage Checklist

Before closing a triage session (single or batch), verify:

- [ ] Classification is recorded (bug / not a bug / duplicate / enhancement)
- [ ] Severity and priority labels are applied
- [ ] Triage comment is posted on the issue
- [ ] Duplicate candidates are linked (if any found)
- [ ] Issue is assigned to an owner (or ownership noted in comment)
- [ ] Reproduction steps are documented (or requested from the reporter)
- [ ] Reporter is notified of the triage outcome via the comment

## Best Practices

- **Triage within 1–2 business days** — even a quick classification helps the reporter know their issue was seen and prevents the untriaged backlog from growing
- **Check the repo's existing labels first** — consistent labeling makes filtering and reporting reliable; don't introduce a parallel taxonomy
- **Stay methodology-neutral** — map priorities to the team's own cadence (Scrum, Kanban, or hybrid) instead of prescribing one
- **Thank the reporter** — a brief acknowledgment in the triage comment builds trust, especially for external contributors
- **Re-triage when new information arrives** — particularly for "cannot reproduce" and "needs info" issues; set a reminder to check back
- **Use the severity matrix, not the reporter's urgency** — a VP filing a low-severity bug doesn't make it P1; business context (not organizational hierarchy) drives priority
- **Don't skip the duplicate search** — finding a duplicate saves the team from investigating the same root cause twice, and linking related issues helps the assignee see the full picture
