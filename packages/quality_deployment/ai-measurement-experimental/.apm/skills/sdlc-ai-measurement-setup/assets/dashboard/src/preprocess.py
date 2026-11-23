"""Preprocessing entry point.

Scans git repositories and generates parquet files with commit data.
"""

import sys
from pathlib import Path

from .config import settings
from .services.git_analyzer import analyze_repository, get_repo_id
from .services.data_store import commits_to_dataframe, save_to_parquet


def preprocess_repositories() -> int:
    """Preprocess all configured repositories.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    repo_paths = settings.get_repo_paths_list()

    if not repo_paths:
        print("Error: No repository paths configured (REPO_PATHS environment variable)")
        return 1

    print(f"Preprocessing {len(repo_paths)} repositories...")
    if settings.since_date:
        print(f"Filtering commits since: {settings.since_date}")

    # Ensure output directory exists
    settings.output_dir.mkdir(parents=True, exist_ok=True)

    success_count = 0
    error_count = 0

    for repo_path in repo_paths:
        if not repo_path.exists():
            print(f"Warning: Repository path does not exist: {repo_path}")
            error_count += 1
            continue

        if not repo_path.is_dir():
            print(f"Warning: Repository path is not a directory: {repo_path}")
            error_count += 1
            continue

        try:
            repo_id = get_repo_id(repo_path)
            print(f"\n{'='*60}")
            print(f"Processing: {repo_id}")
            print(f"Path: {repo_path}")
            print(f"{'='*60}")

            # Analyze repository with new detailed line analysis
            commits = list(analyze_repository(
                repo_path,
                settings.since_date,
                settings.get_excluded_extensions_set(),
                settings.rework_threshold_days,
                verbose=settings.verbose,
            ))

            if not commits:
                print(f"No commits found in {repo_id}")
                continue

            # Convert to DataFrame
            df = commits_to_dataframe(commits)

            # Summary statistics
            ai_commits = df[
                df["ai_model_usage"].notna()
                | df["ai_assist_tool"].notna()
                | df["ai_harness_component"].notna()
                | df["ai_code_contribution"].notna()
            ]
            print(f"\nSummary for {repo_id}:")
            print(f"  Total commits: {len(df)}")
            print(f"  Commits with AI trailers: {len(ai_commits)}")
            print(f"  Lines added (pure): {df['lines_added'].sum():,}")
            print(f"  Lines removed (pure): {df['lines_removed'].sum():,}")
            print(f"  Lines changed: {df['lines_changed'].sum():,}")
            print(f"  Lines reworked: {df['lines_reworked'].sum():,}")

            # Save to parquet
            output_path = settings.get_parquet_path(repo_id)
            save_to_parquet(df, output_path)

            success_count += 1

        except Exception as e:
            print(f"Error processing {repo_path}: {e}")
            error_count += 1

    print(f"\n{'='*60}")
    print(f"Preprocessing complete!")
    print(f"  Successful: {success_count}")
    print(f"  Errors: {error_count}")
    print(f"  Output directory: {settings.output_dir}")
    print(f"{'='*60}")

    return 0 if error_count == 0 else 1


def main() -> None:
    """Main entry point."""
    sys.exit(preprocess_repositories())


if __name__ == "__main__":
    main()
