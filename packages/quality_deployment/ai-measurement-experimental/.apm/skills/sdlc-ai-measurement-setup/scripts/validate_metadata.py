#!/usr/bin/env python3
"""
Validate the current-commit-ai-assist-metadata.ini file.

This script:
1. Validates that only allowed keys are present
2. Warns if Last-updated is more than 60 minutes old
3. Regroups entries by key if they're not properly grouped
4. Verifies that git config core.hooksPath is set to .githooks
"""

import os
import sys
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from collections import OrderedDict

# Constants
ALLOWED_KEYS = [
    "Last-updated",
    "Last-commit",
    "AI-model-usage",
    "AI-assist-tool",
    "AI-harness-component-usage",
]

# Key order for grouping (status keys first, then trailer keys)
KEY_ORDER = [
    "Last-updated",
    "Last-commit",
    "AI-model-usage",
    "AI-assist-tool",
    "AI-harness-component-usage",
]

STALE_THRESHOLD_MINUTES = 60
INI_FILE_PATH = ".githooks/current-commit-ai-assist-metadata.ini"


def find_repo_root() -> Path:
    """Find the repository root by looking for .git directory."""
    current = Path.cwd()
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


def check_git_hooks_path() -> bool:
    """Check if git config core.hooksPath is set to .githooks."""
    try:
        result = subprocess.run(
            ["git", "config", "--get", "core.hooksPath"],
            capture_output=True,
            text=True,
            check=False,
        )
        hooks_path = result.stdout.strip()
        
        if result.returncode != 0 or not hooks_path:
            print("WARNING: git config core.hooksPath is not set.")
            print("Run: git config core.hooksPath .githooks")
            return False
        
        if hooks_path != ".githooks":
            print(f"WARNING: git config core.hooksPath is set to '{hooks_path}' instead of '.githooks'")
            print("Run: git config core.hooksPath .githooks")
            return False
        
        return True
    except FileNotFoundError:
        print("WARNING: git command not found")
        return False


def parse_ini_file(file_path: Path) -> list[tuple[str, str]]:
    """Parse the INI file and return list of (key, value) tuples preserving order."""
    entries = []
    
    if not file_path.exists():
        return entries
    
    with open(file_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            
            if ":" not in line:
                print(f"WARNING: Line {line_num} has invalid format (missing colon): {line}")
                continue
            
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip()
            
            if key and value:
                entries.append((key, value))
    
    return entries


def validate_keys(entries: list[tuple[str, str]]) -> tuple[list[tuple[str, str]], bool]:
    """
    Validate that only allowed keys are present.
    Returns (valid_entries, had_invalid_keys).
    """
    valid_entries = []
    had_invalid = False
    
    for key, value in entries:
        if key in ALLOWED_KEYS:
            valid_entries.append((key, value))
        else:
            print(f"WARNING: Invalid key '{key}' found and will be removed")
            had_invalid = True
    
    return valid_entries, had_invalid


def check_last_updated(entries: list[tuple[str, str]]) -> None:
    """Check if Last-updated is more than 60 minutes old."""
    for key, value in entries:
        if key == "Last-updated":
            try:
                # Parse ISO 8601 timestamp
                # Handle both 'Z' suffix and '+00:00' format
                timestamp_str = value.replace("Z", "+00:00")
                last_updated = datetime.fromisoformat(timestamp_str)
                now = datetime.now(timezone.utc)
                
                age = now - last_updated
                age_minutes = int(age.total_seconds() / 60)
                
                if age_minutes > STALE_THRESHOLD_MINUTES:
                    print(
                        f"WARNING: Current Commit AI Assist metadata has not been updated "
                        f"in the last {age_minutes} minutes. Consider running the skill "
                        f"ai-measurement-setup to update it"
                    )
            except (ValueError, TypeError) as e:
                print(f"WARNING: Could not parse Last-updated timestamp '{value}': {e}")
            return
    
    print("WARNING: No Last-updated entry found in metadata file")


def is_grouped_by_key(entries: list[tuple[str, str]]) -> bool:
    """Check if entries are properly grouped by key."""
    seen_keys = set()
    last_key = None
    
    for key, _ in entries:
        if key != last_key:
            if key in seen_keys:
                return False
            seen_keys.add(key)
            last_key = key
    
    return True


def regroup_entries(entries: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Regroup entries by key in the canonical order."""
    grouped: OrderedDict[str, list[str]] = OrderedDict()
    
    # Initialize with empty lists in canonical order
    for key in KEY_ORDER:
        grouped[key] = []
    
    # Group entries
    for key, value in entries:
        if key in grouped:
            if value not in grouped[key]:  # Avoid duplicates
                grouped[key].append(value)
    
    # Flatten back to list of tuples
    result = []
    for key in KEY_ORDER:
        for value in grouped[key]:
            result.append((key, value))
    
    return result


def write_ini_file(file_path: Path, entries: list[tuple[str, str]]) -> None:
    """Write entries back to the INI file."""
    with open(file_path, "w", encoding="utf-8") as f:
        for key, value in entries:
            f.write(f"{key}: {value}\n")


def main() -> int:
    """Main entry point."""
    repo_root = find_repo_root()
    ini_path = repo_root / INI_FILE_PATH
    
    print(f"Validating {INI_FILE_PATH}...")
    print()
    
    # Check git hooks path configuration
    hooks_ok = check_git_hooks_path()
    if hooks_ok:
        print("✓ git config core.hooksPath is correctly set to .githooks")
    print()
    
    # Check if file exists
    if not ini_path.exists():
        print(f"INFO: {INI_FILE_PATH} does not exist. Nothing to validate.")
        print("Run the ai-measurement-setup skill to create it.")
        return 0
    
    # Parse the file
    entries = parse_ini_file(ini_path)
    
    if not entries:
        print(f"INFO: {INI_FILE_PATH} is empty or has no valid entries.")
        return 0
    
    # Validate keys
    valid_entries, had_invalid = validate_keys(entries)
    
    # Check Last-updated staleness
    check_last_updated(valid_entries)
    print()
    
    # Check grouping and regroup if needed
    file_modified = False
    
    if had_invalid:
        file_modified = True
    
    if not is_grouped_by_key(valid_entries):
        print("INFO: Entries are not grouped by key. Regrouping...")
        valid_entries = regroup_entries(valid_entries)
        file_modified = True
    else:
        # Still regroup to ensure canonical order
        regrouped = regroup_entries(valid_entries)
        if regrouped != valid_entries:
            valid_entries = regrouped
            file_modified = True
    
    # Write back if modified
    if file_modified:
        write_ini_file(ini_path, valid_entries)
        print(f"✓ {INI_FILE_PATH} has been corrected and saved")
    else:
        print(f"✓ {INI_FILE_PATH} is valid")
    
    print()
    print("Current metadata entries:")
    for key, value in valid_entries:
        if key != "Last-updated":
            print(f"  {key}: {value}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
