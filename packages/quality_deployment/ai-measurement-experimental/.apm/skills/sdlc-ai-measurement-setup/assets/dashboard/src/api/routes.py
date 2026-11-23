"""API routes for the dashboard."""

from typing import Optional
from fastapi import APIRouter, Request, Query
import pandas as pd
import numpy as np

from ..models.schemas import (
    RepoSummary,
    AggregatedMetrics,
    ModelUsageStats,
    ToolUsageStats,
)
from .aggregations import (
    calculate_repo_summary,
    calculate_aggregated_metrics,
    calculate_model_usage,
    calculate_tool_usage,
)

router = APIRouter()


def get_data_store(request: Request):
    """Get the data store from app state."""
    return request.app.state.data_store


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@router.get("/repos", response_model=list[str])
async def get_repos(request: Request):
    """Get list of available repositories."""
    ds = get_data_store(request)
    return ds.get_repos()


@router.get("/summary", response_model=AggregatedMetrics)
async def get_summary(request: Request):
    """Get aggregated metrics across all repositories."""
    ds = get_data_store(request)
    return calculate_aggregated_metrics(ds.df)


@router.get("/repos/{repo_name}/summary", response_model=RepoSummary)
async def get_repo_summary(request: Request, repo_name: str):
    """Get summary statistics for a specific repository."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo_name)
    return calculate_repo_summary(df, repo_name)


@router.get("/models/usage", response_model=list[ModelUsageStats])
async def get_model_usage(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
):
    """Get AI model usage statistics."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df
    return calculate_model_usage(df, limit)


@router.get("/tools/usage", response_model=list[ToolUsageStats])
async def get_tool_usage(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results"),
):
    """Get AI assist tool usage statistics."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df
    return calculate_tool_usage(df, limit)


@router.get("/trailers/distinct")
async def get_distinct_trailer_values(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
):
    """Get distinct values for multi-value trailer fields.
    
    Used for populating dropdowns in the edit modal.
    """
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    def extract_unique_values(series):
        """Extract unique values from a series of lists."""
        values = set()
        for item in series.dropna():
            if isinstance(item, (list, tuple, np.ndarray)):
                for v in item:
                    if v:
                        values.add(str(v))
        return sorted(values)

    return {
        "ai_model_usage": extract_unique_values(df["ai_model_usage"]),
        "ai_assist_tool": extract_unique_values(df["ai_assist_tool"]),
        "ai_harness_component": extract_unique_values(df["ai_harness_component"]),
    }


@router.get("/commits")
async def get_commits(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    ai_only: bool = Query(False, description="Only commits with AI trailers"),
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum results"),
):
    """Get commit records with pagination."""
    ds = get_data_store(request)

    # Start with all commits or repo-filtered commits
    if repo:
        df = ds.get_commits_for_repo(repo)
    else:
        df = ds.df
    
    # Apply AI filter if requested
    if ai_only:
        mask = (
            (df["ai_code_contribution"].notna() & (df["ai_code_contribution"] > 0.0))
            | df["ai_model_usage"].notna()
            | df["ai_assist_tool"].notna()
        )
        df = df[mask].copy()

    total = len(df)
    df_page = df.iloc[skip : skip + limit]

    # Convert to records and ensure proper serialization
    records = []
    for _, row in df_page.iterrows():
        record = {
            "commit_hash": row["commit_hash"],
            "commit_title": row.get("commit_title", "No title"),
            "repo_name": row["repo_name"],
            "repo_url": row.get("repo_url") if pd.notna(row.get("repo_url")) else None,
            "author": row["author"],
            "commit_datetime": row["commit_datetime"].isoformat() if pd.notna(row["commit_datetime"]) else None,
            "lines_added": int(row["lines_added"]) if pd.notna(row["lines_added"]) else 0,
            "lines_removed": int(row["lines_removed"]) if pd.notna(row["lines_removed"]) else 0,
            "lines_changed": int(row.get("lines_changed", 0)) if pd.notna(row.get("lines_changed", 0)) else 0,
            "lines_reworked": int(row.get("lines_reworked", 0)) if pd.notna(row.get("lines_reworked", 0)) else 0,
            "ai_model_usage": list(row["ai_model_usage"]) if isinstance(row["ai_model_usage"], (list, tuple, np.ndarray)) else None,
            "ai_assist_tool": list(row["ai_assist_tool"]) if isinstance(row["ai_assist_tool"], (list, tuple, np.ndarray)) else None,
            "ai_harness_component": list(row["ai_harness_component"]) if isinstance(row["ai_harness_component"], (list, tuple, np.ndarray)) else None,
            "ai_code_contribution": float(row["ai_code_contribution"]) if pd.notna(row["ai_code_contribution"]) else None,
            "feature_ai_effectiveness": float(row["feature_ai_effectiveness"]) if pd.notna(row["feature_ai_effectiveness"]) else None,
            "feature_business_value": int(row["feature_business_value"]) if pd.notna(row["feature_business_value"]) else None,
            "feature_problem_complexity": int(row["feature_problem_complexity"]) if pd.notna(row["feature_problem_complexity"]) else None,
        }
        records.append(record)

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": records,
    }


@router.get("/timeseries/contribution")
async def get_contribution_timeseries(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    period: str = Query("week", description="Aggregation period: day, week, month"),
):
    """Get AI code contribution over time."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    # Include all commits, fill null with 0.0 for commits with no AI contribution
    df_filtered = df.copy()
    df_filtered["ai_code_contribution"] = df_filtered["ai_code_contribution"].fillna(0.0)

    if df_filtered.empty:
        return {"metric": "ai_code_contribution", "period": period, "data": []}

    # Set datetime as index for resampling
    df_filtered = df_filtered.set_index("commit_datetime")

    # Determine resampling frequency
    freq_map = {"day": "D", "week": "W", "month": "ME"}
    freq = freq_map.get(period, "W")

    # Resample and aggregate
    resampled = df_filtered["ai_code_contribution"].resample(freq).agg(["mean", "count"])
    resampled = resampled.dropna()

    data = [
        {
            "date": idx.strftime("%Y-%m-%d"),
            "value": round(row["mean"], 3),
            "count": int(row["count"]),
        }
        for idx, row in resampled.iterrows()
    ]

    return {"metric": "ai_code_contribution", "period": period, "data": data}


@router.get("/timeseries/effectiveness")
async def get_effectiveness_timeseries(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    period: str = Query("week", description="Aggregation period: day, week, month"),
):
    """Get AI effectiveness over time."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    # Filter to commits with effectiveness data
    df_filtered = df[df["feature_ai_effectiveness"].notna()].copy()

    if df_filtered.empty:
        return {"metric": "feature_ai_effectiveness", "period": period, "data": []}

    # Set datetime as index for resampling
    df_filtered = df_filtered.set_index("commit_datetime")

    # Determine resampling frequency
    freq_map = {"day": "D", "week": "W", "month": "ME"}
    freq = freq_map.get(period, "W")

    # Resample and aggregate
    resampled = df_filtered["feature_ai_effectiveness"].resample(freq).agg(["mean", "count"])
    resampled = resampled.dropna()

    data = [
        {
            "date": idx.strftime("%Y-%m-%d"),
            "value": round(row["mean"], 3),
            "count": int(row["count"]),
        }
        for idx, row in resampled.iterrows()
    ]

    return {"metric": "feature_ai_effectiveness", "period": period, "data": data}


@router.get("/timeseries/contribution/grouped")
async def get_contribution_timeseries_grouped(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    period: str = Query("week", description="Aggregation period: day, week, month"),
    group_by: str = Query(..., description="Group by: business_value or complexity"),
):
    """Get AI code contribution over time, grouped by business value or complexity."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    # Determine the grouping column
    group_col = "feature_business_value" if group_by == "business_value" else "feature_problem_complexity"

    # Include all commits with group data, fill null contribution with 0.0
    df_filtered = df[df[group_col].notna()].copy()
    df_filtered["ai_code_contribution"] = df_filtered["ai_code_contribution"].fillna(0.0)

    if df_filtered.empty:
        return {"metric": "ai_code_contribution", "period": period, "group_by": group_by, "data": {}}

    # Set datetime as index for resampling
    df_filtered = df_filtered.set_index("commit_datetime")

    # Determine resampling frequency
    freq_map = {"day": "D", "week": "W", "month": "ME"}
    freq = freq_map.get(period, "W")

    # Group by the dimension and resample
    result_data = {}
    for group_value in range(1, 6):
        group_df = df_filtered[df_filtered[group_col] == group_value]
        if group_df.empty:
            result_data[str(group_value)] = []
            continue

        resampled = group_df["ai_code_contribution"].resample(freq).agg(["mean", "count"])
        resampled = resampled.dropna()

        result_data[str(group_value)] = [
            {
                "date": idx.strftime("%Y-%m-%d"),
                "value": round(row["mean"], 3),
                "count": int(row["count"]),
            }
            for idx, row in resampled.iterrows()
        ]

    return {"metric": "ai_code_contribution", "period": period, "group_by": group_by, "data": result_data}


@router.get("/timeseries/effectiveness/grouped")
async def get_effectiveness_timeseries_grouped(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    period: str = Query("week", description="Aggregation period: day, week, month"),
    group_by: str = Query(..., description="Group by: business_value or complexity"),
):
    """Get AI effectiveness over time, grouped by business value or complexity."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    # Determine the grouping column
    group_col = "feature_business_value" if group_by == "business_value" else "feature_problem_complexity"

    # Filter to commits with both effectiveness and group data
    df_filtered = df[
        df["feature_ai_effectiveness"].notna() & df[group_col].notna()
    ].copy()

    if df_filtered.empty:
        return {"metric": "feature_ai_effectiveness", "period": period, "group_by": group_by, "data": {}}

    # Set datetime as index for resampling
    df_filtered = df_filtered.set_index("commit_datetime")

    # Determine resampling frequency
    freq_map = {"day": "D", "week": "W", "month": "ME"}
    freq = freq_map.get(period, "W")

    # Group by the dimension and resample
    result_data = {}
    for group_value in range(1, 6):
        group_df = df_filtered[df_filtered[group_col] == group_value]
        if group_df.empty:
            result_data[str(group_value)] = []
            continue

        resampled = group_df["feature_ai_effectiveness"].resample(freq).agg(["mean", "count"])
        resampled = resampled.dropna()

        result_data[str(group_value)] = [
            {
                "date": idx.strftime("%Y-%m-%d"),
                "value": round(row["mean"], 3),
                "count": int(row["count"]),
            }
            for idx, row in resampled.iterrows()
        ]

    return {"metric": "feature_ai_effectiveness", "period": period, "group_by": group_by, "data": result_data}


@router.get("/timeseries/lines")
async def get_lines_timeseries(
    request: Request,
    repo: Optional[str] = Query(None, description="Filter by repository"),
    period: str = Query("week", description="Aggregation period: day, week, month"),
):
    """Get lines added/removed/changed/reworked over time."""
    ds = get_data_store(request)
    df = ds.get_commits_for_repo(repo) if repo else ds.df

    if df.empty:
        return {"metric": "lines", "period": period, "data": []}

    # Set datetime as index for resampling
    df_indexed = df.set_index("commit_datetime")

    # Determine resampling frequency
    freq_map = {"day": "D", "week": "W", "month": "ME"}
    freq = freq_map.get(period, "W")

    # Get columns with defaults for backward compatibility
    lines_columns = ["lines_added", "lines_removed"]
    if "lines_changed" in df_indexed.columns:
        lines_columns.append("lines_changed")
    if "lines_reworked" in df_indexed.columns:
        lines_columns.append("lines_reworked")

    # Resample and aggregate
    resampled = df_indexed[lines_columns].resample(freq).sum()
    resampled = resampled.fillna(0)

    data = []
    for idx, row in resampled.iterrows():
        point = {
            "date": idx.strftime("%Y-%m-%d"),
            "lines_added": int(row["lines_added"]),
            "lines_removed": int(row["lines_removed"]),
            "lines_changed": int(row.get("lines_changed", 0)),
            "lines_reworked": int(row.get("lines_reworked", 0)),
            "net": int(row["lines_added"] - row["lines_removed"]),
        }
        data.append(point)

    return {"metric": "lines", "period": period, "data": data}
