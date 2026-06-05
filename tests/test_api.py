from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_recalculate_route():
    payload = {
        "delivery_id": "ENT-1001",
        "origin": "Centro de Distribuição",
        "destination": "Cliente A",
        "priority": "media",
    }
    response = client.post("/routes/recalculate", json=payload)
    assert response.status_code == 200
    assert response.json()["delivery_id"] == "ENT-1001"
    assert response.json()["provider_used"] in ["google-maps", "open-street-map", "route-cache"]


def test_fallback_for_high_priority_route():
    payload = {
        "delivery_id": "ENT-ALTA-001",
        "origin": "CD Central",
        "destination": "Cliente Crítico",
        "priority": "alta",
    }
    response = client.post("/routes/recalculate", json=payload)
    assert response.status_code == 200
    assert response.json()["fallback_used"] is True


def test_get_route_not_found():
    response = client.get("/routes/ENT-INEXISTENTE")
    assert response.status_code == 404


def test_gps_event_and_metrics():
    payload = {
        "vehicle_id": "VEI-01",
        "delivery_id": "ENT-1001",
        "latitude": -16.3285,
        "longitude": -48.9534,
    }
    response = client.post("/events/gps", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "evento gps recebido para processamento assincrono"

    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert "gps_events_received" in metrics.json()
