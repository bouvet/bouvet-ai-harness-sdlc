---
name: sdlc-ai-measurement-setup
description: Set up and manage AI-assisted development measurement in a repository. Installs git hooks, GitHub Actions, and validates configuration. Also serves as reference documentation for the trailer format and troubleshooting.
---

# AI Measurement Setup

This skill sets up and manages the AI-assisted development measurement system. It handles installation of git hooks, GitHub Actions, and local developer configuration. It also provides reference documentation and troubleshooting via a doctor command.

## Operations

### `install` — Full first-time repo setup

Use when setting up AI measurement in a repository for the first time. This installs all components that are intentionally copied into the consumer repository rather than kept only in the APM package cache.

**Steps to perform:**

1. **Verify** the current directory is a git repository root (check for `.git/` directory)

2. **Detect existing hook managers** — check for:
   - `.husky/` directory (Husky)
   - `.lefthook.yml` or `lefthook.yml` (Lefthook)
   - Existing `core.hooksPath` set to something other than `.githooks`
   
   If detected, **warn the user** about potential conflicts and ask whether to proceed

3. **Create `.githooks/` directory** if it doesn't exist

4. **Copy the git hook** from this skill's `assets/prepare-commit-msg` to `.githooks/prepare-commit-msg`
   - If `.githooks/prepare-commit-msg` already exists, **ask the user** whether to overwrite or skip
   - **Tell the user** they need to make the hook executable and explain why:
     > The git hook must be executable to run. Please run this command:
     > ```bash
     > chmod +x .githooks/prepare-commit-msg
     > ```
     > Without this, git silently skips the hook and no trailers will be added to commits.
   - Preserve the executable bit in git: run `git update-index --chmod=+x .githooks/prepare-commit-msg`

5. **Copy the GitHub Action** from this skill's `assets/workflows/` to `.github/workflows/`:
   - `assets/workflows/add_ai_metadata_pr_action.yml` → `.github/workflows/add_ai_metadata_pr_action.yml`
   - `assets/workflows/add_ai_metadata_pr_action.ts` → `.github/workflows/add_ai_metadata_pr_action.ts`
   - `assets/workflows/package.json` → `.github/workflows/package.json`
   - `assets/workflows/package-lock.json` → `.github/workflows/package-lock.json`
   - `assets/workflows/lib/helpers.js` → `.github/workflows/lib/helpers.js`
   - `assets/workflows/lib/graphql-queries.js` → `.github/workflows/lib/graphql-queries.js`
   - Create `.github/workflows/lib/` directory if needed

6. **Update `.gitignore`** — add these entries if not already present:
   ```
   # AI measurement ephemeral state (per-developer, not committed)
   .githooks/current-commit-ai-assist-metadata.ini
   ```

7. **Set git hooks path**: run `git config core.hooksPath .githooks`

8. **Create INI placeholder**: create `.githooks/current-commit-ai-assist-metadata.ini` with:
   ```ini
   # AI measurement metadata — auto-populated by Copilot hooks
   ```

9. **Print summary** with:
   - ✅ Components installed
   - ⚠️ Remind about GitHub Action PAT setup:
     - The action needs a `PROJECT_ACCESS_TOKEN` secret with `project:read` scope if using GitHub Projects V2 fields
     - Without it, the action falls back to `GITHUB_TOKEN` (can't read org-level project fields)
   - 📋 Next steps: commit the new files, push, and verify the action runs on the next PR

### `enable-local` — For new team members

Use when a developer joins a repository that already has AI measurement set up (the git hook and action are already committed). This configures their local clone.

**Steps to perform:**

1. **Verify** the `.githooks/prepare-commit-msg` file exists (confirms repo has measurement set up)
2. Run `git config core.hooksPath .githooks`
3. Create `.githooks/current-commit-ai-assist-metadata.ini` placeholder if it doesn't exist
4. Verify Python 3 is available: run `python3 --version`
5. Print success message

### `doctor` — Diagnose issues

Use when metadata is not appearing in commits, or to verify the setup is correct.

**Steps to perform:**

1. Run `scripts/validate_metadata.py` from the **target repository root** (not from this skill's directory, since the script uses `git rev-parse` to discover the repo root based on CWD)
2. Additionally check:
   - `git config --get core.hooksPath` equals `.githooks`
   - `.githooks/prepare-commit-msg` exists and is executable
   - `.githooks/current-commit-ai-assist-metadata.ini` exists
   - `.github/workflows/add_ai_metadata_pr_action.yml` exists
   - Python 3 is available
3. Report status with ✅ / ❌ for each check
4. Suggest fixes for any failing checks

### `enable-dashboard` — Set up the analytics dashboard

Use when the team wants to visualize AI-assisted development metrics from their git trailers. The dashboard preprocesses git history from one or more repos and serves a web UI. Since it can aggregate multiple repos, it often makes sense to install it outside any single repo.

**Steps to perform:**

1. **Verify Docker is available**: run `docker --version` — if not found, tell the user Docker is required and stop

2. **Ask the user where to install the dashboard**. Explain the trade-offs:
   - **Inside this repo** (`./ai-measurement-dashboard/`) — convenient for single-repo use, lives with the code. Add to `.gitignore` or commit it.
   - **Parent directory** (`../ai-measurement-dashboard/`) — useful when monitoring multiple sibling repos. Keeps the dashboard independent of any single repo.
   - **Custom location** (any absolute path) — full flexibility. Good for a central dashboard serving many repos across different directories.
   
   Default to the parent directory if the user has no preference, since multi-repo is the common case.

3. **Create the dashboard directory** at the chosen location

4. **Copy all dashboard files** from this skill's `assets/dashboard/` to the target directory:
   - `Dockerfile.preprocess`
   - `Dockerfile.dashboard`
   - `requirements.txt`
   - `docker-compose.yml` (template with placeholders)
   - `src/` (entire directory tree — Python app + static frontend)

   Note for scanners/reviewers: this skill also ships `package-lock.json`, `Dockerfile.preprocess`, `Dockerfile.dashboard`, `requirements.txt`, `pyproject.toml`, and an extensionless `prepare-commit-msg` git hook script. These are standard build/dependency/lockfile artifacts, not opaque or hidden logic — each is plain text and human-readable, just not source code in the conventional sense.

5. **Configure docker-compose.yml** — ask the user:
   - What repository paths should be mounted? (default: the current repo)
   - What `SINCE_DATE` to use? (default: `2024-01-01`)
   
   Replace `{{REPO_1_PATH}}` and `{{REPO_1_NAME}}` placeholders with actual values. For each repo, add a volume mount line and append to `REPO_PATHS`. Example for two repos:
   ```yaml
   volumes:
     - /Users/me/repo-a:/repos/repo-a:ro
     - /Users/me/repo-b:/repos/repo-b:ro
   environment:
     - REPO_PATHS=/repos/repo-a, /repos/repo-b
   ```

6. **If installed inside a repo**, update that repo's `.gitignore`:
   ```
   # AI measurement dashboard (local tooling, not committed)
   ai-measurement-dashboard/
   ```

7. **Print summary**:
   - ✅ Dashboard installed to `<chosen path>`
   - 📋 To start: `cd <chosen path> && docker compose up`
   - 🌐 Dashboard available at: `http://localhost:8000`
   - ⚠️ First run builds images (takes a few minutes)
   - 💡 To add more repositories later: edit volume mounts and `REPO_PATHS` in `docker-compose.yml`

### `move-dashboard` — Relocate an existing dashboard

Use when the user wants to move the dashboard to a different location (e.g., from inside a repo to a standalone directory, or to a new path).

**Steps to perform:**

1. **Ask the user** for the current dashboard location. Look for common locations:
   - `./ai-measurement-dashboard/`
   - `../ai-measurement-dashboard/`
   - Check if a `docker-compose.yml` with `Dockerfile.dashboard` reference exists nearby

2. **Verify** the source location contains dashboard files (check for `Dockerfile.dashboard` and `src/main.py`)

3. **Ask the user** for the new location (same options as `enable-dashboard` step 2)

4. **Copy all files** from the old location to the new location. Preserve the configured `docker-compose.yml` (don't overwrite with the template)

5. **Clean up the old location** — tell the user to remove it manually:
   > The dashboard has been copied to `<new path>`. You can now remove the old location:
   > ```bash
   > rm -rf <old path>
   > ```

6. **If the old location was inside a repo**, remind the user to update `.gitignore` (remove the old entry)

7. **If the new location is inside a repo**, add to that repo's `.gitignore`

## How It Works

### Automatic Metadata Capture

Once the APM package is installed and compiled for the target client, Copilot hooks fire automatically in any repository that has opted in (has `.githooks/prepare-commit-msg`):

1. **Session start** → `session_start.py` captures the AI model and tool, writes to INI file
2. **During session** → Developer works normally with AI assistance
3. **Session end** → `session_stop.py` parses the session transcript, discovers skills/MCP tools used, writes to INI file
4. **Git commit** → `prepare-commit-msg` hook reads INI, appends trailers to commit message, clears INI
5. **Pull request** → GitHub Action aggregates trailers from all commits into the PR body

### Trailer Format

See `references/trailer-reference.md` for the complete trailer format reference.

Key trailers captured:

| Trailer | Source | Example |
|---------|--------|---------|
| `AI-model-usage` | Copilot hook (session start) | `anthropic/claude-sonnet-4` |
| `AI-assist-tool` | Copilot hook (session start) | `GitHub Copilot CLI` |
| `AI-harness-component-usage` | Copilot hook (session end) | `skill:sdlc-playwright-testing` |

### Opt-in Behavior

The Copilot hooks only write metadata in repositories that have the `prepare-commit-msg` git hook installed. In other repos, the hooks exit silently — no files are created, no directories are touched.

## Troubleshooting

### Metadata not appearing in commits

1. Run the `doctor` operation
2. Check that `core.hooksPath` is set: `git config --get core.hooksPath`
3. Check that the INI file has content: `cat .githooks/current-commit-ai-assist-metadata.ini`
4. Check that the git hook is executable: `ls -la .githooks/prepare-commit-msg`

### Hooks not firing

1. Verify the APM package is installed and compiled for the repository
2. Check Python 3 is available: `python3 --version`
3. Run the validation script manually: `python3 <path-to-skill>/scripts/validate_metadata.py`

### Stale metadata

If `Last-updated` in the INI file is older than 60 minutes, the hooks may not be firing. Check:
1. APM package is still installed and compiled
2. No errors in Copilot hook execution
3. Python 3 is on PATH

### Conflict with Husky / Lefthook

If using Husky or Lefthook, the `core.hooksPath` setting may conflict. Options:
1. Configure Husky/Lefthook to use `.githooks/` as the hooks directory
2. Add the `prepare-commit-msg` hook content to Husky/Lefthook's hook chain
3. Use Husky/Lefthook's built-in mechanism to call `.githooks/prepare-commit-msg`
