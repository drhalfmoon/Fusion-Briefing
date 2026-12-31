import os
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("data") / "test_fusion_pulse.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{db_file}"
    os.environ["GEMINI_API_KEY"] = ""
    os.environ["MOCK_MODE"] = "true"

    from app.config import get_settings
    get_settings.cache_clear()

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert len(data["allowed_categories"]) == 7


def test_mock_ingest_dedup_briefing_saved_and_pdf(client):
    # Trigger mock ingestion
    resp = client.post("/api/ingest", json={"mode": "mock", "briefing_date": "2026-12-31"})
    assert resp.status_code == 200
    run = resp.json()
    run_id = run["id"]

    # Poll until complete
    for _ in range(30):
        status_resp = client.get(f"/api/ingest/status/{run_id}")
        assert status_resp.status_code == 200
        status_data = status_resp.json()
        if status_data["status"] != "running":
            break
        time.sleep(0.1)

    assert status_data["status"] == "completed"
    assert status_data["fetched_count"] == 8
    assert status_data["new_count"] == 8
    assert status_data["triaged_count"] == 8
    assert status_data["highlights_count"] == 4

    # Re-run mock ingestion to verify deduplication
    resp2 = client.post("/api/ingest", json={"mode": "mock", "briefing_date": "2026-12-31"})
    run2_id = resp2.json()["id"]
    for _ in range(30):
        s2 = client.get(f"/api/ingest/status/{run2_id}").json()
        if s2["status"] != "running":
            break
        time.sleep(0.1)
    assert s2["status"] == "completed"
    assert s2["new_count"] == 0

    # Verify briefing endpoint
    b_resp = client.get("/api/briefings/2026-12-31")
    assert b_resp.status_code == 200
    briefing = b_resp.json()
    assert briefing["total_count"] == 8
    assert len(briefing["highlights"]) == 4
    assert len(briefing["field_scan"]) == 4
    assert all(p["significance_score"] >= 8 and p["is_highlight"] for p in briefing["highlights"])
    assert all(len(p["executive_summary"]) > 80 for p in briefing["highlights"])
    assert all(len(p["executive_summary"]) > 80 for p in briefing["field_scan"])

    # Star a paper and save personal notes
    paper_id = briefing["highlights"][0]["id"]
    patch_resp = client.patch(
        f"/api/papers/{paper_id}",
        json={"is_starred": True, "notes": "Check DESC adjoint gradients against SIMSOPT."},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["is_starred"] is True
    assert "DESC" in patch_resp.json()["notes"]

    saved_resp = client.get("/api/papers/saved")
    assert saved_resp.status_code == 200
    assert len(saved_resp.json()) == 1

    # Verify PDF export
    pdf_resp = client.get("/api/briefings/2026-12-31/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


def test_basic_auth_protection(client, monkeypatch):
    from app.config import get_settings

    monkeypatch.setenv("APP_USERNAME", "director")
    monkeypatch.setenv("APP_PASSWORD", "plasma-secret-42")
    get_settings.cache_clear()

    try:
        # /api/health stays open for Render health checks
        assert client.get("/api/health").status_code == 200

        # Protected endpoints reject unauthenticated or wrong credentials
        unauth = client.get("/api/briefings/latest")
        assert unauth.status_code == 401
        assert 'Basic realm="Fusion Pulse"' in unauth.headers.get("www-authenticate", "")

        wrong = client.get("/api/briefings/latest", auth=("director", "wrong"))
        assert wrong.status_code == 401

        # Valid credentials succeed
        ok = client.get("/api/briefings/latest", auth=("director", "plasma-secret-42"))
        assert ok.status_code == 200
    finally:
        monkeypatch.delenv("APP_USERNAME", raising=False)
        monkeypatch.delenv("APP_PASSWORD", raising=False)
        get_settings.cache_clear()
