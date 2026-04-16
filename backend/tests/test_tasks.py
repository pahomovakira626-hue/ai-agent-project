import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_task():
    # Сначала получаем токен
    login_response = client.post("/token", data={
        "username": "teacher1",
        "password": "123456"
    })
    token = login_response.json().get("access_token")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/tasks/", json={
        "input_text": "Тестовая задача"
    }, headers=headers)
    
    assert response.status_code == 201
    assert "id" in response.json()
