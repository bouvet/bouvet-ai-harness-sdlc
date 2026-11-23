"""Extract GitHub artifact links from Azure DevOps work item JSON.

Parses the vstfs:/// artifact link format from work item relations returned by
the MCP wit_get_work_item (with expand=relations) or wit_get_work_items_batch_by_ids
tools and outputs structured data for gh cli usage.

The vstfs URL format is:
    vstfs:///GitHub/PullRequest/{repoGuid}%2f{prNumber}
    vstfs:///GitHub/Commit/{repoGuid}%2f{commitSha}

Known repo GUIDs are hardcoded in DEFAULT_REPO_MAP. Additional mappings
can be supplied via --repo-map flags (overrides built-in entries).

Usage:
    python extract_github_links.py work-item.json
    python extract_github_links.py --type PullRequest work-item.json
    $json | python extract_github_links.py --type PullRequest
    python extract_github_links.py --gh-commands work-item.json
"""

import argparse
import json
import sys
from urllib.parse import unquote
import re

VSTFS_PATTERN = re.compile(
    r"^vstfs:///GitHub/(?P<link_type>[^/]+)/(?P<repo_guid>[0-9a-f-]+)/(?P<identifier>.+)$"
)

GITHUB_LINK_NAMES = {"GitHub Pull Request", "GitHub Commit"}

# Example of a repo GUID mapping. Replace with actual GUIDs and repos as needed.
DEFAULT_REPO_MAP = {
    "00000000-0000-0000-0000-000000000000": "<org>/<repo>"
}


def parse_vstfs_url(url: str) -> dict | None:
    decoded = unquote(url)
    match = VSTFS_PATTERN.match(decoded)
    if not match:
        return None
    return match.groupdict()


def extract_links(work_items: list, repo_map: dict, link_type_filter: str) -> list:
    results = []
    for wi in work_items:
        wi_id = wi.get("id")
        fields = wi.get("fields", {})
        title = fields.get("System.Title", "")
        state = fields.get("System.State", "")
        relations = wi.get("relations") or []

        for rel in relations:
            if rel.get("rel") != "ArtifactLink":
                continue
            attrs = rel.get("attributes", {})
            if attrs.get("name") not in GITHUB_LINK_NAMES:
                continue

            parsed = parse_vstfs_url(rel.get("url", ""))
            if not parsed:
                continue

            link_type = parsed["link_type"]
            if link_type_filter != "All" and link_type != link_type_filter:
                continue

            repo_guid = parsed["repo_guid"]
            identifier = parsed["identifier"]
            repo = repo_map.get(repo_guid)

            gh_command = None
            if repo and link_type == "PullRequest":
                gh_command = f"gh pr view {identifier} --repo {repo}"
            elif repo and link_type == "Commit":
                gh_command = f"gh api repos/{repo}/commits/{identifier}"

            results.append({
                "work_item_id": wi_id,
                "title": title,
                "state": state,
                "link_type": link_type,
                "repo_guid": repo_guid,
                "repo": repo,
                "identifier": identifier,
                "gh_command": gh_command,
            })
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Extract GitHub artifact links from Azure DevOps work item JSON."
    )
    parser.add_argument(
        "--type",
        choices=["All", "PullRequest", "Commit"],
        default="All",
        help="Filter by link type (default: All)",
    )
    parser.add_argument(
        "--repo-map",
        action="append",
        default=[],
        metavar="GUID=owner/repo",
        help="Map a repo GUID to owner/repo. Repeatable.",
    )
    parser.add_argument(
        "--gh-commands",
        action="store_true",
        help="Output only gh cli commands (one per line), skipping links without a repo mapping.",
    )
    parser.add_argument(
        "file",
        nargs="?",
        type=argparse.FileType("r", encoding="utf-8-sig"),
        default=None,
        help="JSON file to read. Falls back to stdin if omitted.",
    )
    args = parser.parse_args()

    repo_map = dict(DEFAULT_REPO_MAP)
    for mapping in args.repo_map:
        if "=" not in mapping:
            parser.error(f"Invalid repo-map format: {mapping}. Expected GUID=owner/repo")
        guid, repo = mapping.split("=", 1)
        repo_map[guid] = repo

    source = args.file if args.file else sys.stdin
    data = json.load(source)

    # Normalize: single work item or array
    if isinstance(data, list):
        work_items = data
    else:
        work_items = [data]

    results = extract_links(work_items, repo_map, args.type)

    if args.gh_commands:
        for r in results:
            if r["gh_command"]:
                print(r["gh_command"])
    else:
        json.dump(results, sys.stdout, indent=2)
        print()


if __name__ == "__main__":
    main()
