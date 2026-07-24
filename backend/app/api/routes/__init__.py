"""
API routes package.

Aggregates all route modules into a single router so main.py
only needs to include one object.
"""

from fastapi import APIRouter

from app.api.routes import (
    hydrostatics_routes,
    stability_routes,
    resistance_routes,
    weight_routes,
    design_routes,
    report_routes,
)

api_router = APIRouter()

api_router.include_router(hydrostatics_routes.router)
api_router.include_router(stability_routes.router)
api_router.include_router(resistance_routes.router)
api_router.include_router(weight_routes.router)
api_router.include_router(design_routes.router)
api_router.include_router(report_routes.router)