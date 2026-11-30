from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.admin import router as admin_router
from app.auth import router
from app.billing import router as billing_router
from app.core.config import get_settings
from app.maintenance import router as maintenance_router
from app.meters import router as meter_router
from app.payments import router as payment_router
from app.resident import router as resident_router
from app.robot import router as robot_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    del app
    yield


def create_app(settings=None) -> FastAPI:
    """Create the API, optionally serving the built SPA for the local showcase."""
    settings = settings or get_settings()
    app = FastAPI(title="Dormitory Management API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Authorization", "Content-Type"],
    )

    # Demo browser paths reuse /admin and /resident, so keep API endpoints under /api.
    api_prefix = "/api" if settings.demo_serve_frontend else ""
    for api_router in (
        router,
        admin_router,
        billing_router,
        meter_router,
        payment_router,
        resident_router,
        maintenance_router,
        robot_router,
    ):
        app.include_router(api_router, prefix=api_prefix)

    @app.get("/health", tags=["health"])
    def health():
        """Process liveness, independent of database availability."""
        return {"status": "ok"}

    if settings.demo_serve_frontend:
        dist_directory = Path(settings.demo_frontend_dist_path).resolve()
        index_file = dist_directory / "index.html"
        if not index_file.is_file():
            raise RuntimeError(
                "DEMO_SERVE_FRONTEND requires a built frontend at "
                f"{index_file}. Run scripts/prepare-demo.ps1 first."
            )

        @app.get("/{frontend_path:path}", include_in_schema=False)
        def demo_frontend(frontend_path: str):
            """Serve Vite assets when present; otherwise let React handle the SPA route."""
            candidate = (dist_directory / frontend_path).resolve()
            if (
                frontend_path
                and candidate.is_file()
                and (candidate == dist_directory or dist_directory in candidate.parents)
            ):
                return FileResponse(candidate)
            return FileResponse(index_file)

    return app


app = create_app()
