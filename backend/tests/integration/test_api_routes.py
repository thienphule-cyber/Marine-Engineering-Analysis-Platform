"""
Integration tests for design management routes, exercising the full
FastAPI app via httpx's ASGI transport (no real network calls).
"""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


VALID_VESSEL_INPUT = {
    "lwl": 10.0,
    "beam": 3.0,
    "draft": 1.0,
    "depth": 1.6,
    "cb": 0.45,
    "cp": 0.62,
    "cm": 0.72,
    "cwp": 0.78,
    "displacement": 4500.0,
    "designSpeed": 25.0,
    "deadrise": 15.0,
    "vesselType": "survey",
}


@pytest.mark.asyncio
async def test_analyze_vessel_returns_all_module_results():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/design/analyze", json=VALID_VESSEL_INPUT)

    assert response.status_code == 200
    body = response.json()
    assert "hydrostatics" in body
    assert "stability" in body
    assert "resistancePower" in body
    assert "weightEstimation" in body
    assert "missionPerformance" in body


@pytest.mark.asyncio
async def test_save_and_fetch_design_roundtrip():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        analyze_response = await client.post("/api/v1/design/analyze", json=VALID_VESSEL_INPUT)
        results = analyze_response.json()

        create_response = await client.post(
            "/api/v1/design",
            json={"name": "Test Design", "input": VALID_VESSEL_INPUT, "results": results},
        )
        assert create_response.status_code == 201
        design_id = create_response.json()["id"]

        fetch_response = await client.get(f"/api/v1/design/{design_id}")
        assert fetch_response.status_code == 200
        assert fetch_response.json()["name"] == "Test Design"

        delete_response = await client.delete(f"/api/v1/design/{design_id}")
        assert delete_response.status_code == 204


@pytest.mark.asyncio
async def test_get_case_studies_returns_computed_results():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/design/case-studies")

    assert response.status_code == 200
    case_studies = response.json()
    assert len(case_studies) >= 2
    assert "results" in case_studies[0]
    assert case_studies[0]["results"]["hydrostatics"]["displacement"] > 0