from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] in ("ok", "degraded")  # "degraded" = PostgreSQL not reachable
    assert body["app_name"] == "AI SQL Assistant"
    assert isinstance(body["database_connected"], bool)


def test_unknown_route_is_404():
    assert client.get("/api/v1/does-not-exist").status_code == 404
