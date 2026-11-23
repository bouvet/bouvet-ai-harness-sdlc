"""FastAPI application entry point."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import settings
from .services.data_store import DataStore
from .api.routes import router

# Initialize FastAPI app
app = FastAPI(
    title="AI Git Trailers Dashboard",
    description="Dashboard for analyzing AI-assisted development metrics from git trailers",
    version="0.1.0",
)

# Initialize data store
data_store = DataStore(settings.data_dir)


@app.on_event("startup")
async def startup_event():
    """Load data on startup."""
    print(f"Loading data from {settings.data_dir}")
    data_store.load()
    repos = data_store.get_repos()
    print(f"Loaded data for {len(repos)} repositories: {repos}")


# Include API routes
app.include_router(router, prefix="/api")


# Get the static files directory
static_dir = Path(__file__).parent / "static"

# Mount static files (if directory exists)
if static_dir.exists():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    @app.get("/")
    async def root():
        return {
            "message": "AI Git Trailers Dashboard API",
            "docs": "/docs",
            "status": "Static files not found - API only mode",
        }


# Make data_store accessible to routes
app.state.data_store = data_store
