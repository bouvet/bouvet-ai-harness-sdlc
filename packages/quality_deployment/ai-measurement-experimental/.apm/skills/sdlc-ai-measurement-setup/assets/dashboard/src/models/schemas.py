"""Pydantic models for API request/response schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CommitRecord(BaseModel):
    """Schema for a single commit record."""

    commit_hash: str = Field(..., description="Git SHA")
    commit_title: str = Field(..., description="Commit title (first line of message)")
    repo_name: str = Field(..., description="Repository identifier (filesystem directory name)")
    repo_url: Optional[str] = Field(None, description="GitHub repository URL")
    author: str = Field(..., description="Commit author")
    commit_datetime: datetime = Field(..., description="Commit timestamp (UTC)")

    # Code metrics
    lines_added: int = Field(0, description="Pure additions: new lines with no corresponding removal")
    lines_removed: int = Field(0, description="Pure deletions: removed lines not replaced by anything")
    lines_changed: int = Field(0, description="Modified lines where original was added > threshold days ago")
    lines_reworked: int = Field(0, description="Modified lines where original was added <= threshold days ago")

    # Multi-value trailers (nullable)
    ai_model_usage: Optional[list[str]] = Field(
        None, description="AI models used (e.g., ['anthropic/claude-opus-4.5'])"
    )
    ai_assist_tool: Optional[list[str]] = Field(
        None, description="AI assist tools (e.g., ['GitHub Copilot VS Code'])"
    )
    ai_harness_component: Optional[list[str]] = Field(
        None, description="Harness components (e.g., ['agent:researcher'])"
    )

    # Single-value trailers (nullable)
    ai_code_contribution: Optional[float] = Field(
        None, ge=0.0, le=1.0, description="AI code contribution (0.0-1.0)"
    )
    feature_ai_effectiveness: Optional[float] = Field(
        None, ge=0.0, le=1.0, description="AI effectiveness rating (0.0-1.0)"
    )
    feature_business_value: Optional[int] = Field(
        None, ge=1, le=5, description="Business value (1-5)"
    )
    feature_problem_complexity: Optional[int] = Field(
        None, ge=1, le=5, description="Problem complexity (1-5)"
    )


class RepoSummary(BaseModel):
    """Summary statistics for a repository."""

    repo_name: str
    total_commits: int
    commits_with_ai_trailers: int
    ai_assisted_percentage: float
    total_lines_added: int
    total_lines_removed: int
    total_lines_changed: int = 0
    total_lines_reworked: int = 0
    ai_assisted_lines_changed: int = 0
    avg_ai_code_contribution: Optional[float] = None
    avg_ai_effectiveness: Optional[float] = None
    date_range_start: Optional[datetime] = None
    date_range_end: Optional[datetime] = None


class AggregatedMetrics(BaseModel):
    """Aggregated metrics across all repositories."""

    total_commits: int
    total_repos: int
    commits_with_ai_trailers: int
    ai_assisted_percentage: float
    total_lines_added: int
    total_lines_removed: int
    total_lines_changed: int = 0
    total_lines_reworked: int = 0
    ai_assisted_lines_changed: int = 0
    avg_ai_code_contribution: Optional[float] = None
    avg_ai_effectiveness: Optional[float] = None


class ModelUsageStats(BaseModel):
    """Usage statistics for an AI model."""

    model: str
    commit_count: int
    percentage: float


class ToolUsageStats(BaseModel):
    """Usage statistics for an AI assist tool."""

    tool: str
    commit_count: int
    percentage: float


class TimeSeriesPoint(BaseModel):
    """A single point in a time series."""

    date: str  # ISO format date (YYYY-MM-DD)
    value: float
    count: int


class TimeSeriesData(BaseModel):
    """Time series data for charts."""

    metric: str
    data: list[TimeSeriesPoint]
