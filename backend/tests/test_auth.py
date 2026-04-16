import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_register():
    response = client.post("/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "Test123456",
        "role": "pedagog"
    })
    assert response.status_code == 201 or response.status_code == 400

def test_login():
    response = client.post("/token", data={
        "username": "teacher1",
        "password": "123456"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
