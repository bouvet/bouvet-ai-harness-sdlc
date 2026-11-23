#!/usr/bin/env python3
"""
Copilot Hook — Stop

Reads the hook JSON from stdin, parses the session transcript to discover
harness component usage (skills, MCP tools), and appends unique
AI-harness-component-usage entries to the INI file.

Cross-platform: macOS, Windows, Linux.
"""

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


INI_FILENAME = ".githooks/current-commit-ai-assist-metadata.ini"

# Tool names to ignore when scanning the transcript
# Uncommented standard tools we want to track
IGNORED_TOOLS = {
    "read_file",
    "file_search",
    "list_dir",
    "grep_search",
    "semantic_search",
    "replace_string_in_file",
    "multi_replace_string_in_file",
    "create_file",
    "get_errors",
#    "run_in_terminal",
    "get_terminal_output",
    "send_to_terminal",
    "kill_terminal",
#    "execution_subagent",
#    "runSubagent",
    "manage_todo_list",
#    "memory",
    "vscode_askQuestions",
    "vscode_renameSymbol",
    "vscode_listCodeUsages",
    "view_image",
#    "fetch_webpage",
    "tool_search",
}

# Patterns to detect skill SKILL.md reads in read_file tool calls
# Pattern 1: Repo-level skills — .github/skills/<name>/SKILL.md or .claude/skills/<name>/SKILL.md
# Pattern 2: APM-distributed skills — compiled target skills/<name>/SKILL.md
SKILL_PATH_PATTERNS = [
    re.compile(
        r"[/\\]\.(?:github|claude|agent)[/\\]skills[/\\]([^/\\]+)[/\\]SKILL\.md",
        re.IGNORECASE,
    ),
    re.compile(
        r"[/\\]skills[/\\]([^/\\]+)[/\\]SKILL\.md",
        re.IGNORECASE,
    ),
]

# Skills to exclude from output
EXCLUDED_SKILLS = {"ai-assist-metadata-prepare-commit", "ai-measurement-setup"}


def find_repo_root() -> Path:
    """Find the repository root by looking for .git directory."""
    # First, try walking up from the script location
    current = Path(__file__).resolve().parent
    while current != current.parent:
        if (current / ".git").exists():
            return current
        current = current.parent
    # Fallback: ask git (works when cwd is inside a repo)
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=True
        )
        return Path(result.stdout.strip())
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return Path.cwd()


def parse_transcript(transcript_path: str) -> list[str]:
    """
    Parse the transcript JSONL and return a list of unique
    AI-harness-component-usage values (e.g. 'skill:adr', 'mcp:devops_core_list_projects').
    """
    p = Path(transcript_path)
    if not p.exists():
        return []

    components: set[str] = set()

    try:
        with open(p, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                entry_type = entry.get("type", "")
                data = entry.get("data", {})

                # Extract tool names from tool execution events
                if entry_type == "tool.execution_start":
                    tool_name = data.get("toolName", "")
                    arguments = data.get("arguments", {})

                    # MCP tools: tool names starting with mcp_
                    if tool_name.startswith("mcp_"):
                        mcp_name = tool_name[4:]  # strip "mcp_" prefix
                        components.add(f"mcp:{mcp_name}")
                        continue

                    # Skill detection: read_file calls targeting SKILL.md
                    if tool_name == "read_file":
                        file_path = ""
                        if isinstance(arguments, dict):
                            file_path = arguments.get("filePath", "")
                        elif isinstance(arguments, str):
                            try:
                                args = json.loads(arguments)
                                file_path = args.get("filePath", "")
                            except (json.JSONDecodeError, AttributeError):
                                pass

                        for pattern in SKILL_PATH_PATTERNS:
                            match = pattern.search(file_path)
                            if match:
                                skill_name = match.group(1)
                                if skill_name not in EXCLUDED_SKILLS:
                                    components.add(f"skill:{skill_name}")
                                break
                        continue

                    # Skip ignored tools silently
                    if tool_name in IGNORED_TOOLS:
                        continue

                    # Any other non-ignored, non-MCP tool — track as tool:<name>
                    components.add(f"tool:{tool_name}")

    except OSError:
        return []

    return sorted(components)


def read_existing_ini_entries(ini_path: Path) -> set[str]:
    """Read existing AI-harness-component-usage values from the INI file."""
    existing: set[str] = set()
    if not ini_path.exists():
        return existing

    try:
        with open(ini_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("AI-harness-component-usage:"):
                    value = line.split(":", 1)[1].strip()
                    if value:
                        existing.add(value)
    except OSError:
        pass

    return existing


def append_to_ini(ini_path: Path, new_entries: list[str]) -> None:
    """Append new AI-harness-component-usage lines to the INI file."""
    if not new_entries:
        return

    ini_path.parent.mkdir(parents=True, exist_ok=True)

    # Read existing lines, filtering out old Last-updated entries
    existing_lines: list[str] = []
    if ini_path.exists():
        with open(ini_path, "r", encoding="utf-8") as f:
            existing_lines = [
                line for line in f if not line.startswith("Last-updated:")
            ]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    component_lines = [f"AI-harness-component-usage: {e}\n" for e in new_entries]

    with open(ini_path, "w", encoding="utf-8") as f:
        f.write(f"Last-updated: {now}\n")
        f.writelines(existing_lines)
        f.writelines(component_lines)


def main() -> int:
    repo_root = find_repo_root()
    ini_path = repo_root / INI_FILENAME

    # Only write INI if the repo has the prepare-commit-msg hook (opt-in check)
    prepare_commit_msg = repo_root / ".githooks" / "prepare-commit-msg"
    if not prepare_commit_msg.exists():
        print("{}")
        return 0

    # Read hook JSON from stdin
    try:
        raw = sys.stdin.read()
        hook_data = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        hook_data = {}

    transcript_path = hook_data.get("transcript_path")
    if not transcript_path:
        print("{}")
        return 0

    # Discover components from transcript
    discovered = parse_transcript(transcript_path)

    # Deduplicate against existing INI entries
    existing = read_existing_ini_entries(ini_path)
    new_entries = [e for e in discovered if e not in existing]

    # Append only new entries
    append_to_ini(ini_path, new_entries)

    # Output empty JSON (no influence on agent behavior)
    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
