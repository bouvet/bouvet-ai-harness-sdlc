#!/usr/bin/env python3
"""
Copilot Hook — SessionStart

Reads the hook JSON from stdin, extracts model and transcript metadata,
and appends AI-model-usage and AI-assist-tool to the INI file.

Cross-platform: macOS, Windows, Linux.
"""

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


# Model name → provider mapping (first match wins)
MODEL_PROVIDER_PATTERNS = [
    (re.compile(r"^claude-", re.IGNORECASE), "anthropic"),
    (re.compile(r"^(gpt-|o[1-4]-|o[1-4]$)", re.IGNORECASE), "openai"),
    (re.compile(r"^gemini-", re.IGNORECASE), "google"),
]

INI_FILENAME = ".githooks/current-commit-ai-assist-metadata.ini"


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


def resolve_model_usage(model: str) -> str:
    """Map a model name to provider/model format."""
    if not model:
        return "unknown/unknown"
    for pattern, provider in MODEL_PROVIDER_PATTERNS:
        if pattern.search(model):
            return f"{provider}/{model}"
    return f"unknown/{model}"


def resolve_assist_tool(transcript_path: str | None) -> str:
    """Determine AI-assist-tool from the transcript's session.start entry."""
    if not transcript_path:
        return "Unknown"

    p = Path(transcript_path)
    if not p.exists():
        return "Unknown"

    try:
        with open(p, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
        if not first_line:
            return "Unknown"

        entry = json.loads(first_line)
        data = entry.get("data", {})
        producer = data.get("producer", "")

        if producer == "copilot-agent":
            if data.get("vscodeVersion"):
                return "GitHub Copilot VS Code"
            return "GitHub Copilot CLI"

        return "Unknown"
    except (json.JSONDecodeError, OSError):
        return "Unknown"


def append_to_ini(ini_path: Path, model_usage: str, assist_tool: str) -> None:
    """Append AI-model-usage and AI-assist-tool lines to the INI file."""
    ini_path.parent.mkdir(parents=True, exist_ok=True)

    # Read existing lines, filtering out old Last-updated entries
    existing_lines: list[str] = []
    if ini_path.exists():
        with open(ini_path, "r", encoding="utf-8") as f:
            existing_lines = [
                line for line in f if not line.startswith("Last-updated:")
            ]

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new_lines = [
        f"Last-updated: {now}\n",
        f"AI-model-usage: {model_usage}\n",
        f"AI-assist-tool: {assist_tool}\n",
    ]

    with open(ini_path, "w", encoding="utf-8") as f:
        f.write(f"Last-updated: {now}\n")
        f.writelines(existing_lines)
        f.writelines(new_lines[1:])  # model-usage and assist-tool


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

    model = hook_data.get("model", "")
    transcript_path = hook_data.get("transcript_path")

    model_usage = resolve_model_usage(model)
    assist_tool = resolve_assist_tool(transcript_path)

    append_to_ini(ini_path, model_usage, assist_tool)

    # Output empty JSON (no influence on agent behavior)
    print("{}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
