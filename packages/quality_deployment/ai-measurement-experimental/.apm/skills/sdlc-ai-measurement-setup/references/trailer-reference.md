# AI Assist Measurement — Trailer Reference

This document describes the git trailer format used by the AI-assist measurement system to track AI-assisted development metadata.

## Overview

Git trailers are key-value pairs appended to commit messages. The measurement system captures metadata about AI tool usage and adds it as trailers automatically via a `prepare-commit-msg` git hook.

## Trailer Keys

### Automatically Captured (via Copilot hooks)

| Trailer | Format | Description |
|---------|--------|-------------|
| `AI-model-usage` | `<provider>/<model>` | The AI model used during the session |
| `AI-assist-tool` | Tool name string | The IDE or tool used for AI assistance |
| `AI-harness-component-usage` | `<type>:<name>` | Harness components used (skills, MCP tools, agents) |

### Manually Set (on PR body by developer)

| Trailer | Format | Description |
|---------|--------|-------------|
| `AI-code-contribution` | `0.0-1.0` | Fraction of code in the PR that was AI-generated |
| `Feature-AI-effectiveness` | `0.0-1.0` | Developer's assessment of AI effectiveness for this work |

### Pulled from Linked Issues (via GitHub Projects)

| Trailer | Format | Description |
|---------|--------|-------------|
| `Feature-business-value` | `1-5` | Business value rating from the linked issue's project field |
| `Feature-problem-complexity` | `1-5` | Problem complexity rating from the linked issue's project field |

## Provider Mapping

The `AI-model-usage` trailer maps model names to providers:

| Model Pattern | Provider | Examples |
|--------------|----------|----------|
| `claude-*` | `anthropic` | `anthropic/claude-sonnet-4`, `anthropic/claude-opus-4` |
| `gpt-*`, `o1-*`, `o3-*`, `o4-*` | `openai` | `openai/gpt-4o`, `openai/o3-mini` |
| `gemini-*` | `google` | `google/gemini-2.0-flash` |
| Other | `unknown` | `unknown/custom-model` |

## AI-assist-tool Values

Known tool identifiers:

| Value | Description |
|-------|-------------|
| `GitHub Copilot VS Code` | GitHub Copilot in VS Code |
| `GitHub Copilot CLI` | GitHub Copilot CLI (terminal agent) |
| `GitHub Copilot Visual Studio` | GitHub Copilot in Visual Studio |
| `GitHub Copilot Jetbrains Rider` | GitHub Copilot in JetBrains Rider |
| `Claude Code` | Anthropic Claude Code CLI |
| `Google Antigravity` | Google's AI coding assistant |
| `Google Jules` | Google Jules agent |
| `OpenCode` | OpenCode CLI |
| `Zed` | Zed editor AI assistant |

## Component Usage Types

The `AI-harness-component-usage` trailer uses a type prefix:

| Type | Description | Example |
|------|-------------|---------|
| `skill:` | A harness skill was invoked | `skill:sdlc-architecture-decision-records` |
| `mcp:` | An MCP server tool was called | `mcp:context7_query_docs` |
| `tool:` | A non-standard tool was used | `tool:run_in_terminal` |

## Example Commit Message

```
feat: implement user authentication

Adds JWT-based authentication with bcrypt password hashing.

AI-model-usage: anthropic/claude-sonnet-4
AI-assist-tool: GitHub Copilot CLI
AI-harness-component-usage: skill:sdlc-playwright-testing
AI-harness-component-usage: mcp:context7_query_docs
```

## Data Flow

1. **Session start** → `session_start.py` writes `AI-model-usage` and `AI-assist-tool` to INI file
2. **During session** → Developer works with AI assistance
3. **Session end** → `session_stop.py` parses transcript, writes `AI-harness-component-usage` entries
4. **Git commit** → `prepare-commit-msg` hook reads INI, appends trailers to commit message, clears INI
5. **Pull request** → GitHub Action aggregates trailers from all commits into PR body
6. **Dashboard** → Reads PR metadata for analytics and visualization

## INI File Format

The intermediate INI file (`.githooks/current-commit-ai-assist-metadata.ini`) uses a simple key-value format:

```ini
Last-updated: 2026-04-30T12:00:00Z
AI-model-usage: anthropic/claude-sonnet-4
AI-assist-tool: GitHub Copilot CLI
AI-harness-component-usage: skill:sdlc-playwright-testing
AI-harness-component-usage: mcp:context7_query_docs
```

- `Last-updated` is for staleness detection and is NOT included as a trailer
- `Last-commit` is written after a commit clears the file and is NOT included as a trailer
- Multiple values for the same key are supported (one per line)
- The file is cleared after each commit
