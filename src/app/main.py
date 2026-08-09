"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from src.app.config import get_settings
from src.api.v1 import auctions, scraping, constructive

settings = get_settings()


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title=settings.api_title,
        debug=settings.debug,
        docs_url="/docs" if settings.debug else None,
        redoc_url="/redoc" if settings.debug else None,
        version="0.1.0",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount static files
    static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "static")
    if os.path.exists(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    # Serve constructive analyzer HTML
    @app.get("/constructive-analyzer")
    async def serve_analyzer():
        """Serve the constructive analyzer UI."""
        from fastapi.responses import FileResponse
        analyzer_path = os.path.join(static_dir, "constructive-analyzer.html")
        if os.path.exists(analyzer_path):
            return FileResponse(analyzer_path)
        return {"error": "Analyzer UI not found"}

    # Health check endpoint
    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {"status": "ok", "version": "0.1.0"}

    # API v1 root
    @app.get(f"{settings.api_prefix}/")
    async def api_root():
        """API root endpoint."""
        return {
            "message": "Real Estate Auction Scraper API",
            "version": "0.1.0",
            "docs": "/docs",
            "tools": {
                "constructive_analyzer": "/constructive-analyzer",
            },
            "endpoints": {
                "auctions": f"{settings.api_prefix}/auctions",
                "scraping": f"{settings.api_prefix}/scraping",
                "constructive": f"{settings.api_prefix}/constructive",
            },
        }

    # Include routers
    app.include_router(
        auctions.router,
        prefix=settings.api_prefix,
    )
    app.include_router(
        scraping.router,
        prefix=settings.api_prefix,
    )
    app.include_router(
        constructive.router,
        prefix=settings.api_prefix,
    )

    return app


# Create the app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
