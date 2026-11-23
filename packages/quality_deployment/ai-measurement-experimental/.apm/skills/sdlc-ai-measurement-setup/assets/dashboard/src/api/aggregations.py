"""Data aggregation logic for API responses."""

from collections import Counter
from typing import Optional

import pandas as pd
import numpy as np

from ..models.schemas import (
    RepoSummary,
    AggregatedMetrics,
    ModelUsageStats,
    ToolUsageStats,
)


def calculate_repo_summary(df: pd.DataFrame, repo_name: str) -> RepoSummary:
    """Calculate summary statistics for a repository.

    Args:
        df: DataFrame with commits for the repository.
        repo_name: Name of the repository.

    Returns:
        RepoSummary with calculated statistics.
    """
    if df.empty:
        return RepoSummary(
            repo_name=repo_name,
            total_commits=0,
            commits_with_ai_trailers=0,
            ai_assisted_percentage=0.0,
            total_lines_added=0,
            total_lines_removed=0,
            total_lines_changed=0,
            total_lines_reworked=0,
            ai_assisted_lines_changed=0,
        )

    # Count commits with AI assistance (any AI trailer present)
    ai_mask = (
        (df["ai_code_contribution"].notna() & (df["ai_code_contribution"] > 0.0))
        | df["ai_model_usage"].notna()
        | df["ai_assist_tool"].notna()
    )

    total_commits = len(df)
    ai_commits = int(ai_mask.sum())
    ai_percentage = (ai_commits / total_commits * 100) if total_commits > 0 else 0.0

    # Calculate AI-assisted lines changed: sum of all line changes * ai_code_contribution
    # For commits without AI contribution, this contributes 0
    ai_contrib_filled = df["ai_code_contribution"].fillna(0.0)
    
    # Get lines_changed and lines_reworked with defaults for backward compatibility
    lines_changed = df.get("lines_changed", pd.Series([0] * len(df))).fillna(0)
    lines_reworked = df.get("lines_reworked", pd.Series([0] * len(df))).fillna(0)
    
    total_lines_per_commit = df["lines_added"] + df["lines_removed"] + lines_changed + lines_reworked
    ai_assisted_lines = int((total_lines_per_commit * ai_contrib_filled).sum())

    # Calculate averages (fill null with 0.0 to include commits with no AI contribution)
    avg_contrib = df["ai_code_contribution"].fillna(0.0).mean()
    avg_effect = df["feature_ai_effectiveness"].mean()

    return RepoSummary(
        repo_name=repo_name,
        total_commits=total_commits,
        commits_with_ai_trailers=ai_commits,
        ai_assisted_percentage=round(ai_percentage, 2),
        total_lines_added=int(df["lines_added"].sum()),
        total_lines_removed=int(df["lines_removed"].sum()),
        total_lines_changed=int(lines_changed.sum()),
        total_lines_reworked=int(lines_reworked.sum()),
        ai_assisted_lines_changed=ai_assisted_lines,
        avg_ai_code_contribution=round(avg_contrib, 3) if pd.notna(avg_contrib) else None,
        avg_ai_effectiveness=round(avg_effect, 3) if pd.notna(avg_effect) else None,
        date_range_start=df["commit_datetime"].min() if not df.empty else None,
        date_range_end=df["commit_datetime"].max() if not df.empty else None,
    )


def calculate_aggregated_metrics(df: pd.DataFrame) -> AggregatedMetrics:
    """Calculate aggregated metrics across all repositories.

    Args:
        df: DataFrame with all commits.

    Returns:
        AggregatedMetrics with calculated statistics.
    """
    if df.empty:
        return AggregatedMetrics(
            total_commits=0,
            total_repos=0,
            commits_with_ai_trailers=0,
            ai_assisted_percentage=0.0,
            total_lines_added=0,
            total_lines_removed=0,
            total_lines_changed=0,
            total_lines_reworked=0,
            ai_assisted_lines_changed=0,
        )

    # Count commits with AI assistance (any AI trailer present)
    ai_mask = (
        (df["ai_code_contribution"].notna() & (df["ai_code_contribution"] > 0.0))
        | df["ai_model_usage"].notna()
        | df["ai_assist_tool"].notna()
    )

    total_commits = len(df)
    ai_commits = int(ai_mask.sum())
    ai_percentage = (ai_commits / total_commits * 100) if total_commits > 0 else 0.0

    # Calculate AI-assisted lines changed: sum of all line changes * ai_code_contribution
    # For commits without AI contribution, this contributes 0
    ai_contrib_filled = df["ai_code_contribution"].fillna(0.0)
    
    # Get lines_changed and lines_reworked with defaults for backward compatibility
    lines_changed = df.get("lines_changed", pd.Series([0] * len(df))).fillna(0)
    lines_reworked = df.get("lines_reworked", pd.Series([0] * len(df))).fillna(0)
    
    total_lines_per_commit = df["lines_added"] + df["lines_removed"] + lines_changed + lines_reworked
    ai_assisted_lines = int((total_lines_per_commit * ai_contrib_filled).sum())

    # Calculate averages (fill null with 0.0 to include commits with no AI contribution)
    avg_contrib = df["ai_code_contribution"].fillna(0.0).mean()
    avg_effect = df["feature_ai_effectiveness"].mean()

    return AggregatedMetrics(
        total_commits=total_commits,
        total_repos=df["repo_name"].nunique(),
        commits_with_ai_trailers=ai_commits,
        ai_assisted_percentage=round(ai_percentage, 2),
        total_lines_added=int(df["lines_added"].sum()),
        total_lines_removed=int(df["lines_removed"].sum()),
        total_lines_changed=int(lines_changed.sum()),
        total_lines_reworked=int(lines_reworked.sum()),
        ai_assisted_lines_changed=ai_assisted_lines,
        avg_ai_code_contribution=round(avg_contrib, 3) if pd.notna(avg_contrib) else None,
        avg_ai_effectiveness=round(avg_effect, 3) if pd.notna(avg_effect) else None,
    )


def calculate_model_usage(df: pd.DataFrame, limit: int = 20) -> list[ModelUsageStats]:
    """Calculate AI model usage statistics.

    Args:
        df: DataFrame with commits.
        limit: Maximum number of results.

    Returns:
        List of ModelUsageStats sorted by commit count.
    """
    # Flatten model usage lists
    model_counts: Counter[str] = Counter()

    for models in df["ai_model_usage"].dropna():
        if isinstance(models, (list, tuple, np.ndarray)):
            for model in models:
                model_counts[model] += 1

    if not model_counts:
        return []

    total = sum(model_counts.values())
    result = []

    for model, count in model_counts.most_common(limit):
        result.append(
            ModelUsageStats(
                model=model,
                commit_count=count,
                percentage=round(count / total * 100, 2),
            )
        )

    return result


def calculate_tool_usage(df: pd.DataFrame, limit: int = 20) -> list[ToolUsageStats]:
    """Calculate AI tool usage statistics.

    Args:
        df: DataFrame with commits.
        limit: Maximum number of results.

    Returns:
        List of ToolUsageStats sorted by commit count.
    """
    # Flatten tool usage lists
    tool_counts: Counter[str] = Counter()

    for tools in df["ai_assist_tool"].dropna():
        if isinstance(tools, (list, tuple, np.ndarray)):
            for tool in tools:
                tool_counts[tool] += 1

    if not tool_counts:
        return []

    total = sum(tool_counts.values())
    result = []

    for tool, count in tool_counts.most_common(limit):
        result.append(
            ToolUsageStats(
                tool=tool,
                commit_count=count,
                percentage=round(count / total * 100, 2),
            )
        )

    return result
