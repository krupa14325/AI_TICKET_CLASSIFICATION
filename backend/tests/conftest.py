import os
import sys
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="ticket_tests_"))
os.environ["DATABASE_URL"] = f"sqlite:///{(_TMP / 'test.db').as_posix()}"
os.environ["JWT_SECRET"] = "test-secret-key-0123456789abcdef-0123456789"
os.environ["GEMINI_API_KEY"] = ""
os.environ["GOOGLE_API_KEY"] = ""

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def auth_headers(client):
    response = client.post(
        "/api/auth/login",
        json={"username": "analyst", "password": "analyst123"},
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def analyze_payload():
    return {
        "title": "VPN not working from home",
        "description": "Cannot connect to the company VPN after login.",
        "symptoms": "VPN authentication error, tunnel does not come up",
        "affected_service": "VPN Gateway",
        "application": "VPN",
        "environment": "Remote",
    }


@pytest.fixture
def analyzed_ticket(client, auth_headers, analyze_payload):
    response = client.post(
        "/api/tickets/analyze",
        json=analyze_payload,
        headers=auth_headers,
    )
    assert response.status_code == 201, response.text
    return response.json()
