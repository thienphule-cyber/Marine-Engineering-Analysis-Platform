from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import get_settings
from app.api.routes import api_router

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description=(
        "Reusable engineering analysis platform for the preliminary design "
        "of small marine vessels. Accepts parametric principal dimensions "
        "and form coefficients as input — no CAD/hull geometry required."
    ),
    debug=settings.app_debug,
)

# ---- CORS: allow the frontend (served separately, e.g. via a static
# file server on a different port) to call this API. ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Ensure CORS headers are present even on unhandled exceptions.

    Without this handler, an uncaught error returns a 500 response
    that bypasses CORSMiddleware's header injection, which the
    browser then reports as a network failure rather than a real
    HTTP error — making the actual server-side bug much harder to
    diagnose from the frontend. This handler does not hide or replace
    the error; it only ensures the browser can see it.
    """
    origin = request.headers.get("origin")
    response = JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {exc}"},
    )
    if origin in settings.cors_origins_list:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
    return response


# ---- API routes, all under the configured prefix (default /api/v1) ----
app.include_router(api_router, prefix=settings.api_prefix)

# ---- Static file serving for generated reports (Module 4) ----
# report_generator.py returns download URLs of the form
# /reports/files/{filename}; this mount makes those URLs resolve.
_report_output_dir = Path(settings.report_output_dir)
_report_output_dir.mkdir(parents=True, exist_ok=True)
app.mount("/reports/files", StaticFiles(directory=str(_report_output_dir)), name="report-files")


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    """
    Basic liveness check. Used to verify the backend is running and
    reachable before the frontend attempts real API calls (e.g. during
    local development setup).
    """
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.api_version,
        "environment": settings.app_env,
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.is_development,
    )