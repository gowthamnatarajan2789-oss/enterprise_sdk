"""Main API application"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from ..settings import settings

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Enterprise Agent Development Kit Platform API",
    version=settings.app_version,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs_url": f"{settings.api_prefix}/docs"
    }


# Import and include routers here
# from ..routers import workflows, agents, pipelines
# app.include_router(workflows.router, prefix=settings.api_prefix)
# app.include_router(agents.router, prefix=settings.api_prefix)
# app.include_router(pipelines.router, prefix=settings.api_prefix)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower()
    )
