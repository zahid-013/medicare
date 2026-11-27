import pytest
from app.main import create_app

@pytest.fixture
def client(tmp_path):
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db")})
    return app.test_client()

def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Clinic care" in response.data

def test_register_and_login(client):
    response = client.post("/register", data={"name":"Test Patient", "email":"patient@example.com", "password":"secret123", "role":"patient"}, follow_redirects=True)
    assert response.status_code == 200
    response = client.post("/login", data={"email":"patient@example.com", "password":"secret123"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Dashboard" in response.data

def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
