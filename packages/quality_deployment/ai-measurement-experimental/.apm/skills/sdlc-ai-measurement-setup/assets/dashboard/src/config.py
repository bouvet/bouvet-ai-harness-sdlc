"""Configuration management using pydantic-settings."""

from pathlib import Path
from typing import Optional

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Repository paths (comma-separated)
    repo_paths: str = ""

    # Output directory for parquet files
    output_dir: Path = Path("/data")

    # Only process commits after this date (YYYY-MM-DD format, empty for all)
    since_date: Optional[str] = None

    # Data directory for dashboard (where to load parquet files from)
    data_dir: Path = Path("/data")

    # Server settings
    host: str = "0.0.0.0"
    port: int = 8000

    # Rework detection settings
    rework_threshold_days: int = 7

    # File extension filtering (comma-separated list of extensions to exclude)
    excluded_file_extensions: str = ".txt,.md,.png,.jpg,.jpeg,.gif,.bmp,.ico,.svg,.webp,.tiff,.tif"

    # Verbose output (per-commit details)
    verbose: bool = True

    @field_validator("repo_paths", mode="before")
    @classmethod
    def validate_repo_paths(cls, v: str) -> str:
        """Ensure repo_paths is a string."""
        return v or ""

    @field_validator("since_date", mode="before")
    @classmethod
    def validate_since_date(cls, v: Optional[str]) -> Optional[str]:
        """Convert empty string to None."""
        if v is None or v.strip() == "":
            return None
        return v.strip()

    def get_repo_paths_list(self) -> list[Path]:
        """Get repository paths as a list of Path objects."""
        if not self.repo_paths:
            return []
        return [Path(p.strip()) for p in self.repo_paths.split(",") if p.strip()]

    def get_parquet_path(self, repo_id: str) -> Path:
        """Get the parquet file path for a given repository ID."""
        return self.output_dir / f"{repo_id}-commit-preprocessing.parquet"

    def get_excluded_extensions_set(self) -> set[str]:
        """Get excluded file extensions as a set for efficient lookup.
        
        Returns:
            Set of lowercase extensions (e.g., {'.txt', '.md'}).
        """
        if not self.excluded_file_extensions:
            return set()
        return {
            ext.strip().lower() if ext.strip().startswith('.') else f".{ext.strip().lower()}"
            for ext in self.excluded_file_extensions.split(",")
            if ext.strip()
        }

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
