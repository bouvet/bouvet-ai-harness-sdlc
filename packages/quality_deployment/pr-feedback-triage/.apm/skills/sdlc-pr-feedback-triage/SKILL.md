---
name: sdlc-pr-feedback-triage
description: Fetch, classify, and address pull request feedback. Use when the user asks to process PR comments, reviewer feedback, review threads, or PR suggestions.
---

# PR Feedback Triage

Process PR feedback critically before changing code. Do not blindly apply reviewer suggestions.

## When To Use

Use for:

- "Fix PR comments"
- "Address review feedback"
- "Go through PR #123"
- "What did reviewers say?"
- "Implement approved PR feedback"

Do not use for creating PRs, writing PR descriptions, or doing an original code review.

## Tooling

Prefer `gh` CLI using the user's authenticated session.

Useful commands:

```bash
gh pr view <number> --json title,body,headRefName,baseRefName,state,headRefOid
gh api repos/{owner}/{repo}/pulls/<number>/comments --paginate
gh api repos/{owner}/{repo}/issues/<number>/comments --paginate
git remote -v
```

Fetch review thread IDs through GitHub GraphQL when replies or thread resolution are needed.

## Workflow

### 1. Fetch

1. Determine owner/repo from `git remote -v`.
2. Identify PR number and head branch/commit.
3. Check out the PR branch or exact head commit if needed.
4. Fetch inline review comments and conversation comments.
5. Extract commenter, file, line, body, thread/comment IDs.

### 2. Classify

Classify each item:

| Category | Meaning | Default action |
|---|---|---|
| Bug | Genuine defect, crash risk, incorrect behavior | Recommend fix |
| Improvement | Valid maintainability, performance, or clarity improvement | Recommend fix if aligned |
| Style/Convention | Formatting, naming, structure | Fix only if project convention supports it |
| Design Decision | Product/UX/API choice | Ask user |
| Technically Incorrect | Reviewer claim is wrong in context | Recommend skip |
| Redundant | Already handled or no practical effect | Recommend skip |
| Already Resolved | Later commit already fixed it | Recommend reply/resolve |

Treat security-impacting feedback as high priority, but verify the claim before recommending a fix.

### 3. Present Triage

Before editing code, present a table:

```markdown
| # | File | Comment | Category | Recommendation |
|---|---|---|---|---|
| 1 | `path/file` | <summary> | Bug | Fix: <reason> |
| 2 | `path/file` | <summary> | Technically Incorrect | Skip: <reason> |
```

Ask user which items to implement. Do not edit until approved.

### 4. Implement Approved Items

For each approved item:

1. Read relevant files.
2. Make surgical changes.
3. Avoid unrelated refactors.
4. Use implementation subagents only for complex multi-file work.
5. Preserve security boundaries and existing conventions.

### 5. Verify

Run existing repo verification from instructions, docs, package scripts, or CI.

Show:

- Changed files
- Verification commands/results
- Skipped items and why

### 6. Reply On PR

Ask user before posting replies or resolving threads.

All AI-authored replies must start with:

`[AI-assisted]`

Reply patterns:

- Fixed: `[AI-assisted] Fixed - <brief change>`
- Skipped: `[AI-assisted] Won't fix - <technical reason>`
- Design decision: `[AI-assisted] Noted - <user decision>`
- Deferred: `[AI-assisted] Acknowledged - tracking for future work`

Resolve threads only after user approval.

## Edge Cases

- Conflicting comments: present both, ask user.
- Comment already fixed: mark `Already Resolved`.
- Question rather than suggestion: classify as informational.
- Automated reviewer comments: verify carefully; false positives are common.
