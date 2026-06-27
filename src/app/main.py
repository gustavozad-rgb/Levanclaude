"""FastAPI application factory."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app.config import get_settings
from src.api.v1 import auctions, scraping, financial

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
            "endpoints": {
                "auctions": f"{settings.api_prefix}/auctions",
                "scraping": f"{settings.api_prefix}/scraping",
                "financial": f"{settings.api_prefix}/financial",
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
        financial.router,
        prefix=settings.api_prefix,
    )

    return app


# Create the app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
