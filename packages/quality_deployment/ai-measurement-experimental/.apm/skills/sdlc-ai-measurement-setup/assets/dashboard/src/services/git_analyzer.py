"""Git repository analysis using GitPython and subprocess.

Extracts commit information including trailers and line statistics.
"""

import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator, Optional

from git import Repo, NULL_TREE
from git.exc import GitCommandError, InvalidGitRepositoryError
from git.objects.commit import Commit

from .trailer_parser import parse_trailers, ParsedTrailers
from .data_store import CommitData


@dataclass
class PerformanceMetrics:
    """Tracks timing metrics for repository analysis."""
    total_commits: int = 0
    total_diffs: int = 0
    total_blames: int = 0
    time_diff: float = 0.0
    time_blame: float = 0.0
    time_trailer: float = 0.0
    
    def print_summary(self, repo_name: str, elapsed: float) -> None:
        """Print a summary of timing metrics."""
        accounted = self.time_diff + self.time_blame + self.time_trailer
        
        print(f"\n  Performance metrics for {repo_name}:")
        print(f"    Commits: {self.total_commits}, Diffs: {self.total_diffs}, Blames: {self.total_blames}")
        if elapsed > 0:
            print(f"    Diff generation: {self.time_diff:5.1f}s ({100*self.time_diff/elapsed:4.1f}%)")
            print(f"    Blame lookups:   {self.time_blame:5.1f}s ({100*self.time_blame/elapsed:4.1f}%)")
            print(f"    Trailer parsing: {self.time_trailer:5.1f}s ({100*self.time_trailer/elapsed:4.1f}%)")
            if self.total_blames > 0:
                print(f"    Avg blame:       {1000*self.time_blame/self.total_blames:.0f}ms")


def blame_file(
    repo_path: Path,
    commit_hash: str,
    file_path: str,
) -> dict[int, datetime]:
    """Get line origin dates using git blame --porcelain.
    
    Args:
        repo_path: Path to the repository.
        commit_hash: The commit to blame at.
        file_path: Path to the file within the repo.
        
    Returns:
        Dictionary mapping line_number -> datetime when that line was added.
    """
    try:
        result = subprocess.run(
            ["git", "blame", "--porcelain", commit_hash, "--", file_path],
            cwd=repo_path,
            capture_output=True,
            encoding='utf-8',
            errors='replace',
            check=True,
        )
    except subprocess.CalledProcessError:
        return {}
    except Exception:
        return {}
    
    line_origins: dict[int, datetime] = {}
    current_line = 0
    current_timestamp: Optional[int] = None
    
    for line in result.stdout.split('\n'):
        if not line:
            continue
        
        # Parse commit line: "sha orig_line final_line [count]"
        if len(line) >= 40 and line[0] in '0123456789abcdef':
            parts = line.split()
            if len(parts) >= 3:
                try:
                    current_line = int(parts[2])
                except (ValueError, IndexError):
                    pass
        
        # Parse committer timestamp
        elif line.startswith('committer-time '):
            try:
                current_timestamp = int(line.split()[1])
            except (ValueError, IndexError):
                pass
        
        # Tab-prefixed = content line, marks end of this entry
        elif line.startswith('\t') and current_line > 0 and current_timestamp is not None:
            line_origins[current_line] = datetime.fromtimestamp(
                current_timestamp, tz=timezone.utc
            )
    
    return line_origins


@dataclass
class ModifiedLineInfo:
    """Info about a line that was modified (removed and replaced)."""
    old_line_number: int
    old_content: str


@dataclass
class DiffParseResult:
    """Result of parsing a unified diff."""
    pure_additions: int = 0           # New lines not replacing anything
    pure_deletions: int = 0           # Deleted lines not replaced by anything
    modified_lines: list[ModifiedLineInfo] = field(default_factory=list)  # Old lines that were modified


def get_github_url(repo_path: Path) -> Optional[str]:
    """Extract GitHub URL from git remote origin.

    Converts SSH URLs to HTTPS format.

    Args:
        repo_path: Path to the repository.

    Returns:
        GitHub HTTPS URL or None if not a GitHub repo.
    """
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
        )
        url = result.stdout.strip()
        
        # Convert SSH URL to HTTPS
        # git@github.com:org/repo.git -> https://github.com/org/repo
        if url.startswith("git@github.com:"):
            url = url.replace("git@github.com:", "https://github.com/")
        
        # Remove .git suffix if present
        if url.endswith(".git"):
            url = url[:-4]
        
        # Only return if it's a GitHub URL
        if "github.com" in url:
            return url
        
        return None
    except (subprocess.CalledProcessError, Exception):
        return None


def get_repo_id(repo_path: Path) -> str:
    """Get repository ID from filesystem path.

    Args:
        repo_path: Path to the repository.

    Returns:
        The directory name as the repo ID.
    """
    return repo_path.resolve().name


def get_default_branch(repo: Repo) -> str:
    """Detect the default branch of a repository.

    Tries common default branch names and falls back to HEAD.

    Args:
        repo: GitPython Repo object.

    Returns:
        The name of the default branch.
    """
    # Check for common default branch names
    for branch_name in ["main", "master", "develop", "development"]:
        try:
            if branch_name in repo.heads:
                return branch_name
        except Exception:
            continue

    # Fall back to HEAD
    try:
        return repo.head.reference.name
    except Exception:
        # Last resort: return "HEAD"
        return "HEAD"


def get_commit_stats_bulk(repo_path: Path, since_date: Optional[str] = None) -> dict[str, tuple[int, int]]:
    """Get lines added/removed for all commits using git log --numstat.

    This is much faster than calling diff_stats on each commit individually.

    Args:
        repo_path: Path to the repository.
        since_date: Optional date filter (YYYY-MM-DD format).

    Returns:
        Dictionary mapping commit hash to (lines_added, lines_removed).
    """
    cmd = [
        "git", "log",
        "--numstat",
        "--format=%H",  # Just the commit hash
    ]

    if since_date:
        cmd.append(f"--since={since_date}")

    try:
        result = subprocess.run(
            cmd,
            cwd=repo_path,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"Error running git log: {e.stderr}")
        return {}

    stats: dict[str, tuple[int, int]] = {}
    current_hash = None
    current_added = 0
    current_removed = 0

    for line in result.stdout.split("\n"):
        line = line.strip()
        if not line:
            continue

        # Check if this is a commit hash (40 hex characters)
        if len(line) == 40 and all(c in "0123456789abcdef" for c in line):
            # Save previous commit stats
            if current_hash:
                stats[current_hash] = (current_added, current_removed)
            # Start new commit
            current_hash = line
            current_added = 0
            current_removed = 0
        elif current_hash:
            # Parse numstat line: added<tab>removed<tab>filename
            parts = line.split("\t")
            if len(parts) >= 2:
                try:
                    # Binary files show "-" instead of numbers
                    added = int(parts[0]) if parts[0] != "-" else 0
                    removed = int(parts[1]) if parts[1] != "-" else 0
                    current_added += added
                    current_removed += removed
                except ValueError:
                    pass

    # Save last commit
    if current_hash:
        stats[current_hash] = (current_added, current_removed)

    return stats


def get_commit_notes_bulk(repo: Repo) -> dict[str, str]:
    """Get all git notes for commits in the default namespace.

    Uses GitPython's git command interface to fetch notes in bulk.
    First lists all commits with notes, then fetches each note's content.

    Args:
        repo: GitPython Repo object.

    Returns:
        Dictionary mapping commit hash to note content.
    """
    notes: dict[str, str] = {}

    try:
        # List all notes: outputs "<note_sha> <commit_sha>" per line
        notes_list = repo.git.notes('list')
        if not notes_list.strip():
            return notes

        # Parse the list to get commit hashes that have notes
        for line in notes_list.strip().split('\n'):
            parts = line.strip().split()
            if len(parts) >= 2:
                commit_hash = parts[1]
                try:
                    # Fetch the note content for this commit
                    note_content = repo.git.notes('show', commit_hash)
                    notes[commit_hash] = note_content
                except GitCommandError:
                    # Note might have been removed between list and show
                    pass

    except GitCommandError:
        # No notes exist in the repository
        pass

    return notes


def parse_unified_diff(patch_bytes: bytes) -> DiffParseResult:
    """Parse unified diff to distinguish pure adds/deletes from modifications.
    
    Modifications are identified as adjacent -/+ blocks in the diff.
    
    Args:
        patch_bytes: Raw patch bytes from GitPython's diff.diff
        
    Returns:
        DiffParseResult with categorized line changes.
    """
    if not patch_bytes:
        return DiffParseResult()
    
    try:
        patch = patch_bytes.decode('utf-8', errors='replace')
    except Exception:
        return DiffParseResult()
    
    lines = patch.split('\n')
    
    pure_additions = 0
    pure_deletions = 0
    modified_lines: list[ModifiedLineInfo] = []
    
    # Track line numbers via hunk headers
    hunk_pattern = re.compile(r'^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@')
    old_line_no = 0
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Parse hunk header for line numbers
        hunk_match = hunk_pattern.match(line)
        if hunk_match:
            old_line_no = int(hunk_match.group(1))
            i += 1
            continue
        
        # Collect adjacent removed block
        if line.startswith('-') and not line.startswith('---'):
            removed_block: list[tuple[int, str]] = []
            
            while i < len(lines) and lines[i].startswith('-') and not lines[i].startswith('---'):
                removed_block.append((old_line_no, lines[i][1:]))
                old_line_no += 1
                i += 1
            
            # Check if followed by added block (= modification)
            added_count = 0
            while i < len(lines) and lines[i].startswith('+') and not lines[i].startswith('+++'):
                added_count += 1
                i += 1
            
            if added_count > 0:
                # This is a modification block
                for line_no, content in removed_block:
                    modified_lines.append(ModifiedLineInfo(line_no, content))
                # Excess additions are pure additions
                if added_count > len(removed_block):
                    pure_additions += added_count - len(removed_block)
            else:
                # Pure deletions (no replacement)
                pure_deletions += len(removed_block)
                
        elif line.startswith('+') and not line.startswith('+++'):
            # Pure addition (not after a removal block)
            pure_additions += 1
            i += 1
        elif line.startswith(' '):
            # Context line
            old_line_no += 1
            i += 1
        else:
            i += 1
    
    return DiffParseResult(
        pure_additions=pure_additions,
        pure_deletions=pure_deletions,
        modified_lines=modified_lines
    )


def is_code_file(file_path: str, excluded_extensions: set[str]) -> bool:
    """Check if a file should be included based on extension filtering.
    
    Args:
        file_path: Path to the file.
        excluded_extensions: Set of lowercase extensions to exclude (e.g., {'.txt', '.md'}).
        
    Returns:
        True if file should be included (is a code file), False otherwise.
    """
    if not file_path or not excluded_extensions:
        return True
    
    # Get extension
    if '.' in file_path:
        ext = '.' + file_path.rsplit('.', 1)[-1].lower()
    else:
        # Files without extensions are included by default
        return True
    
    return ext not in excluded_extensions


def categorize_modifications(
    origin_dates: dict[int, datetime],
    commit_datetime: datetime,
    threshold_days: int
) -> tuple[int, int]:
    """Categorize modified lines as Changed vs Reworked.
    
    Changed: Original line was added > threshold days ago.
    Reworked: Original line was added <= threshold days ago.
    
    Args:
        origin_dates: Mapping of line number to when the line was originally added.
        commit_datetime: When the current commit was made.
        threshold_days: Number of days threshold for rework detection.
        
    Returns:
        Tuple of (changed_count, reworked_count).
    """
    threshold = timedelta(days=threshold_days)
    changed = 0
    reworked = 0
    
    for _line_no, origin_date in origin_dates.items():
        age = commit_datetime - origin_date
        if age <= threshold:
            reworked += 1  # Recently added, now modified = rework
        else:
            changed += 1   # Old line modified = normal change
    
    return changed, reworked


def analyze_commit_detailed(
    repo: Repo,
    repo_path: Path,
    commit: Commit,
    excluded_extensions: set[str],
    rework_threshold_days: int,
    metrics: Optional[PerformanceMetrics] = None,
    max_parallel_blames: int = 4
) -> dict[str, int]:
    """Analyze a single commit and return detailed line change stats.
    
    Uses subprocess-based blame with parallel processing for speed.
    
    Args:
        repo: GitPython Repo object.
        repo_path: Path to the repository (for subprocess blame).
        commit: The commit to analyze.
        excluded_extensions: Set of file extensions to exclude.
        rework_threshold_days: Days threshold for rework detection.
        metrics: Optional performance metrics tracker.
        max_parallel_blames: Maximum concurrent blame operations (default 4).
        
    Returns:
        Dictionary with lines_added, lines_removed, lines_changed, lines_reworked.
    """
    parent = commit.parents[0] if commit.parents else NULL_TREE
    parent_hash = parent.hexsha if parent != NULL_TREE else None
    commit_datetime = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
    
    total_added = 0
    total_removed = 0
    total_changed = 0
    total_reworked = 0
    
    # Time diff generation
    t_start = time.perf_counter()
    try:
        diffs = parent.diff(commit, create_patch=True)
        diffs_list = list(diffs)
    except Exception:
        return {
            "lines_added": 0,
            "lines_removed": 0,
            "lines_changed": 0,
            "lines_reworked": 0,
        }
    t_diff = time.perf_counter() - t_start
    
    if metrics:
        metrics.time_diff += t_diff
        metrics.total_diffs += len(diffs_list)
    
    # First pass: parse diffs and collect blame tasks
    # Each task: (file_path, modified_line_numbers)
    blame_tasks: list[tuple[str, set[int]]] = []
    
    for diff in diffs_list:
        file_path = diff.b_path or diff.a_path
        
        if not is_code_file(file_path, excluded_extensions):
            continue
        
        parse_result = parse_unified_diff(diff.diff)
        total_added += parse_result.pure_additions
        total_removed += parse_result.pure_deletions
        
        # Only blame if there are modified lines (optimization: skip pure add/delete)
        if parse_result.modified_lines and diff.a_path and parent_hash:
            # Collect the specific line numbers that were modified
            modified_line_numbers = {m.old_line_number for m in parse_result.modified_lines}
            blame_tasks.append((diff.a_path, modified_line_numbers))
    
    # Execute blame tasks
    if blame_tasks and parent_hash:
        t_start = time.perf_counter()
        
        if metrics:
            metrics.total_blames += len(blame_tasks)
        
        def process_blame(task: tuple[str, set[int]]) -> tuple[int, int]:
            """Run blame and return (changed, reworked) counts."""
            file_path, modified_lines = task
            try:
                all_origin_dates = blame_file(repo_path, parent_hash, file_path)
                # Filter to only the lines that were actually modified
                origin_dates = {
                    line_no: date for line_no, date in all_origin_dates.items()
                    if line_no in modified_lines
                }
                if origin_dates:
                    changed, reworked = categorize_modifications(
                        origin_dates, commit_datetime, rework_threshold_days
                    )
                    # Lines we couldn't get blame for → count as changed
                    unblamed = len(modified_lines) - len(origin_dates)
                    return changed + unblamed, reworked
                else:
                    return len(modified_lines), 0  # Blame failed - count all as changed
            except Exception:
                return len(modified_lines), 0
        
        # Use parallel processing for multiple blame tasks
        if len(blame_tasks) > 1 and max_parallel_blames > 1:
            with ThreadPoolExecutor(max_workers=min(max_parallel_blames, len(blame_tasks))) as executor:
                results = list(executor.map(process_blame, blame_tasks))
            for changed, reworked in results:
                total_changed += changed
                total_reworked += reworked
        else:
            # Single task - run sequentially
            for task in blame_tasks:
                changed, reworked = process_blame(task)
                total_changed += changed
                total_reworked += reworked
        
        if metrics:
            metrics.time_blame += time.perf_counter() - t_start
    
    return {
        "lines_added": total_added,
        "lines_removed": total_removed,
        "lines_changed": total_changed,
        "lines_reworked": total_reworked,
        "_debug_num_diffs": len(diffs_list),
        "_debug_num_blames": len(blame_tasks),
    }


def analyze_repository(
    repo_path: Path,
    since_date: Optional[str] = None,
    excluded_extensions: Optional[set[str]] = None,
    rework_threshold_days: int = 7,
    verbose: bool = False,
) -> Iterator[CommitData]:
    """Analyze a git repository and yield commit data.

    Args:
        repo_path: Path to the repository.
        since_date: Optional date filter (YYYY-MM-DD format).
        excluded_extensions: Set of file extensions to exclude from line stats.
        rework_threshold_days: Days threshold for rework detection (default 7).
        verbose: If True, print detailed per-commit progress.

    Yields:
        CommitData for each commit in the repository.
    """
    if excluded_extensions is None:
        excluded_extensions = set()
        
    try:
        repo = Repo(repo_path)
    except InvalidGitRepositoryError:
        print(f"Not a valid git repository: {repo_path}")
        return

    repo_id = get_repo_id(repo_path)
    repo_url = get_github_url(repo_path)
    default_branch = get_default_branch(repo)

    print(f"Analyzing repository: {repo_id} (branch: {default_branch})")
    print(f"  Rework threshold: {rework_threshold_days} days")
    if excluded_extensions:
        print(f"  Excluded extensions: {', '.join(sorted(excluded_extensions))}")

    # Get git notes for all commits (notes override commit message trailers)
    print("  Fetching git notes...")
    commit_notes = get_commit_notes_bulk(repo)
    if commit_notes:
        print(f"  Found {len(commit_notes)} commits with notes")

    # Build git log arguments
    log_args = [default_branch]

    # Count commits first for progress reporting
    print("  Analyzing commits with detailed diff/blame...")
    
    # Initialize performance tracking
    metrics = PerformanceMetrics()
    repo_start_time = time.perf_counter()
    
    # Parse since_date if provided (for filtering in Python)
    since_dt: Optional[datetime] = None
    if since_date:
        try:
            since_dt = datetime.strptime(since_date, '%Y-%m-%d').replace(tzinfo=timezone.utc)
        except ValueError:
            print(f"Warning: Invalid since_date format: {since_date}. Expected YYYY-MM-DD")
    
    # Iterate through commits
    commit_count = 0
    for commit in repo.iter_commits(*log_args):
        # Filter by date if since_date is provided
        if since_dt:
            commit_dt = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
            if commit_dt < since_dt:
                continue
        commit_count += 1
        metrics.total_commits += 1
        
        commit_start = time.perf_counter()
        
        # Get detailed line stats using diff and blame (with parallel processing)
        stats = analyze_commit_detailed(
            repo, repo_path, commit, excluded_extensions, rework_threshold_days,
            metrics, max_parallel_blames=4
        )

        commit_title = commit.summary
        commit_hexsha = commit.hexsha
        author_name = commit.author.name
        committed_date = commit.committed_date

        # Time trailer parsing
        t_start = time.perf_counter()
        # Check if this commit has a git note (notes completely override trailers)
        if commit_hexsha in commit_notes:
            # Parse trailers from the git note content
            trailers = parse_trailers(commit_notes[commit_hexsha])
        else:
            # Parse trailers using GitPython's built-in parser (strict git format)
            from .trailer_parser import parse_trailers_from_dict, parse_trailers
            
            # Get trailers from GitPython (handles multi-line values correctly)
            raw_trailers = commit.trailers_dict
            trailers = parse_trailers_from_dict(raw_trailers)
            
            # Fallback: If no valid trailers found, try manual parsing for non-standard format
            if not trailers.has_any_ai_trailer():
                trailers_fallback = parse_trailers(commit.message)
                if trailers_fallback.has_any_ai_trailer():
                    trailers = trailers_fallback
        metrics.time_trailer += time.perf_counter() - t_start
        
        commit_elapsed = time.perf_counter() - commit_start

        # Verbose per-commit output
        if verbose:
            num_diffs = stats.get("_debug_num_diffs", 0)
            num_blames = stats.get("_debug_num_blames", 0)
            print(f"    [{commit_count:4d}] {commit_hexsha[:8]} | "
                  f"{num_diffs:3d} diffs, {num_blames:2d} blames | "
                  f"+{stats['lines_added']:4d} -{stats['lines_removed']:4d} "
                  f"~{stats['lines_changed']:3d} r{stats['lines_reworked']:3d} | "
                  f"{commit_elapsed*1000:6.0f}ms | {commit_title[:40]}")

        # Convert commit datetime to UTC
        commit_dt = datetime.fromtimestamp(committed_date, tz=timezone.utc)

        yield CommitData(
            commit_hash=commit_hexsha,
            commit_title=commit_title,
            repo_name=repo_id,
            repo_url=repo_url,
            author=author_name,
            commit_datetime=commit_dt,
            lines_added=stats["lines_added"],
            lines_removed=stats["lines_removed"],
            lines_changed=stats["lines_changed"],
            lines_reworked=stats["lines_reworked"],
            trailers=trailers,
        )

    total_elapsed = time.perf_counter() - repo_start_time
    print(f"  Processed {commit_count} commits in {total_elapsed:.2f}s")
    
    # Print performance summary
    metrics.print_summary(repo_id, total_elapsed)


def analyze_multiple_repositories(
    repo_paths: list[Path],
    since_date: Optional[str] = None,
    excluded_extensions: Optional[set[str]] = None,
    rework_threshold_days: int = 7,
) -> dict[str, list[CommitData]]:
    """Analyze multiple repositories and return commits grouped by repo.

    Args:
        repo_paths: List of paths to repositories.
        since_date: Optional date filter (YYYY-MM-DD format).
        excluded_extensions: Set of file extensions to exclude from line stats.
        rework_threshold_days: Days threshold for rework detection (default 7).

    Returns:
        Dictionary mapping repo_id to list of CommitData.
    """
    result: dict[str, list[CommitData]] = {}

    for repo_path in repo_paths:
        repo_id = get_repo_id(repo_path)
        commits = list(analyze_repository(
            repo_path, since_date, excluded_extensions, rework_threshold_days
        ))
        if commits:
            result[repo_id] = commits

    return result
