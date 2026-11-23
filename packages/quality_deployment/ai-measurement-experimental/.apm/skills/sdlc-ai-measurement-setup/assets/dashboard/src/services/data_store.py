"""Pandas/Parquet data storage operations.

Handles reading and writing commit data to Parquet files.
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

from .trailer_parser import ParsedTrailers


@dataclass
class CommitData:
    """Extracted data from a single commit."""

    commit_hash: str
    commit_title: str
    repo_name: str
    repo_url: Optional[str]
    author: str
    commit_datetime: datetime
    lines_added: int
    lines_removed: int
    lines_changed: int
    lines_reworked: int
    trailers: ParsedTrailers


# DataFrame column schema
COLUMNS = [
    "commit_hash",
    "commit_title",
    "repo_name",
    "repo_url",
    "author",
    "commit_datetime",
    "lines_added",
    "lines_removed",
    "lines_changed",
    "lines_reworked",
    "ai_model_usage",
    "ai_assist_tool",
    "ai_harness_component",
    "ai_code_contribution",
    "feature_ai_effectiveness",
    "feature_business_value",
    "feature_problem_complexity",
]


def commits_to_dataframe(commits: list[CommitData]) -> pd.DataFrame:
    """Convert a list of CommitData to a pandas DataFrame.

    Args:
        commits: List of CommitData objects.

    Returns:
        DataFrame with commit data.
    """
    rows = []
    for commit in commits:
        row = {
            "commit_hash": commit.commit_hash,
            "commit_title": commit.commit_title,
            "repo_name": commit.repo_name,
            "repo_url": commit.repo_url,
            "author": commit.author,
            "commit_datetime": commit.commit_datetime,
            "lines_added": commit.lines_added,
            "lines_removed": commit.lines_removed,
            "lines_changed": commit.lines_changed,
            "lines_reworked": commit.lines_reworked,
            **commit.trailers.to_dict(),
        }
        rows.append(row)

    df = pd.DataFrame(rows, columns=COLUMNS)

    # Ensure proper dtypes
    df["commit_datetime"] = pd.to_datetime(df["commit_datetime"], utc=True)
    df["lines_added"] = df["lines_added"].astype(int)
    df["lines_removed"] = df["lines_removed"].astype(int)
    df["lines_changed"] = df["lines_changed"].astype(int)
    df["lines_reworked"] = df["lines_reworked"].astype(int)

    return df


def save_to_parquet(df: pd.DataFrame, output_path: Path) -> None:
    """Save DataFrame to a Parquet file.

    Args:
        df: DataFrame to save.
        output_path: Path to the output file.
    """
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save to parquet
    df.to_parquet(output_path, index=False, engine="pyarrow")
    print(f"Saved {len(df)} commits to {output_path}")


def load_from_parquet(input_path: Path) -> pd.DataFrame:
    """Load DataFrame from a Parquet file.

    Args:
        input_path: Path to the input file.

    Returns:
        DataFrame with commit data.
    """
    df = pd.read_parquet(input_path, engine="pyarrow")
    return df


def load_all_parquet_files(data_dir: Path) -> pd.DataFrame:
    """Load and concatenate all parquet files from a directory.

    Args:
        data_dir: Directory containing parquet files.

    Returns:
        Concatenated DataFrame with all commit data.
    """
    parquet_files = list(data_dir.glob("*-commit-preprocessing.parquet"))

    if not parquet_files:
        print(f"No parquet files found in {data_dir}")
        return pd.DataFrame(columns=COLUMNS)

    dfs = []
    for pf in parquet_files:
        try:
            df = load_from_parquet(pf)
            dfs.append(df)
            print(f"Loaded {len(df)} commits from {pf.name}")
        except Exception as e:
            print(f"Error loading {pf}: {e}")

    if not dfs:
        return pd.DataFrame(columns=COLUMNS)

    combined = pd.concat(dfs, ignore_index=True)
    print(f"Total: {len(combined)} commits from {len(dfs)} repositories")
    return combined


def get_parquet_filename(repo_id: str) -> str:
    """Get the parquet filename for a repository.

    Args:
        repo_id: Repository identifier.

    Returns:
        Parquet filename.
    """
    return f"{repo_id}-commit-preprocessing.parquet"


class DataStore:
    """In-memory data store backed by Parquet files."""

    def __init__(self, data_dir: Path):
        """Initialize the data store.

        Args:
            data_dir: Directory containing parquet files.
        """
        self.data_dir = data_dir
        self._df: Optional[pd.DataFrame] = None

    def load(self) -> None:
        """Load all data from parquet files."""
        self._df = load_all_parquet_files(self.data_dir)

    @property
    def df(self) -> pd.DataFrame:
        """Get the DataFrame, loading if necessary."""
        if self._df is None:
            self.load()
        return self._df

    def reload(self) -> None:
        """Force reload of data from disk."""
        self._df = None
        self.load()

    def get_repos(self) -> list[str]:
        """Get list of unique repository names."""
        return self.df["repo_name"].unique().tolist()

    def get_commits_for_repo(self, repo_name: str) -> pd.DataFrame:
        """Get commits for a specific repository."""
        return self.df[self.df["repo_name"] == repo_name].copy()

    def get_commits_with_ai_trailers(self) -> pd.DataFrame:
        """Get commits that are truly AI-assisted.
        
        Only includes commits where ai_code_contribution > 0.0.
        """
        df = self.df
        mask = df["ai_code_contribution"].notna() & (df["ai_code_contribution"] > 0.0)
        return df[mask].copy()

    def get_date_range(self) -> tuple[Optional[pd.Timestamp], Optional[pd.Timestamp]]:
        """Get the date range of commits."""
        if self.df.empty:
            return None, None
        return self.df["commit_datetime"].min(), self.df["commit_datetime"].max()
