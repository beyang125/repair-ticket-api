"""Automated tests for the Repair Shop Ticket API."""
import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app

URL = "/api/v1/tickets"
SAMPLE = {"customer_name": "Juan Dela Cruz", "device": "Android phone", "problem": "Broken screen"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Give every test its own empty database, so real tickets are never touched."""
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as test_client:
        yield test_client


def create_sample(client):
    return client.post(URL, json=SAMPLE).json()


def test_create_ticket(client):
    response = client.post(URL, json=SAMPLE)
    assert response.status_code == 201
    assert response.json()["device"] == "Android phone"
    assert response.json()["status"] == "pending"


def test_read_tickets(client):
    ticket = create_sample(client)
    assert client.get(URL).json() == [ticket]
    response = client.get(f"{URL}/{ticket['id']}")
    assert response.status_code == 200
    assert response.json() == ticket


def test_update_ticket(client):
    ticket = create_sample(client)
    response = client.put(f"{URL}/{ticket['id']}", json={**SAMPLE, "status": "done"})
    assert response.status_code == 200
    assert client.get(f"{URL}/{ticket['id']}").json()["status"] == "done"


def test_delete_ticket(client):
    ticket = create_sample(client)
    assert client.delete(f"{URL}/{ticket['id']}").status_code == 200
    assert client.get(f"{URL}/{ticket['id']}").status_code == 404


def test_missing_fields_return_400(client):
    response = client.post(URL, json={"device": "Laptop"})
    assert response.status_code == 400
    assert "error" in response.json()


def test_unknown_ticket_returns_404(client):
    response = client.get(f"{URL}/999")
    assert response.status_code == 404
    assert response.json() == {"error": "Ticket not found"}


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
