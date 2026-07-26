import os
import tempfile

import pytest

from app import create_app, init_db


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    os.close(db_fd)

    app = create_app({"TESTING": True, "DATABASE": db_path})
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

    os.remove(db_path)


def test_public_lead_submission(client):
    response = client.post(
        "/leads",
        data={
            "name": "Alicia",
            "email": "alicia@example.com",
            "company": "Northwind",
            "source": "Website",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Thanks" in response.data


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302


def test_member_can_update_status(client):
    client.post(
        "/login",
        data={"username": "member", "password": "member"},
        follow_redirects=True,
    )
    client.post(
        "/leads",
        data={
            "name": "Ben",
            "email": "ben@example.com",
            "company": "Contoso",
            "source": "Referral",
        },
    )
    response = client.post(
        "/leads/1/status",
        data={"status": "Qualified"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Qualified" in response.data


def test_api_requires_login(client):
    response = client.get("/api/leads")
    assert response.status_code == 401
    assert response.is_json
    assert response.get_json()["error"] == "Authentication required"


def test_member_cannot_assign_lead(client):
    client.post(
        "/login",
        data={"username": "member", "password": "member"},
        follow_redirects=True,
    )
    client.post(
        "/leads",
        data={
            "name": "Cass",
            "email": "cass@example.com",
            "company": "Fabrikam",
            "source": "LinkedIn",
        },
    )
    response = client.post(
        "/leads/1/assign",
        data={"assigned_to": "2"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"permission" in response.data.lower()


def test_admin_can_assign_lead(client):
    client.post(
        "/login",
        data={"username": "admin", "password": "admin"},
        follow_redirects=True,
    )
    client.post(
        "/leads",
        data={
            "name": "Cass",
            "email": "cass@example.com",
            "company": "Fabrikam",
            "source": "LinkedIn",
        },
    )
    response = client.post(
        "/leads/1/assign",
        data={"assigned_to": "2"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Assigned" in response.data
