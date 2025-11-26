import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_user_success():
    """Тест успешного создания пользователя"""
    response = client.post("/api/v1/users/", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })
    assert response.status_code == 201
    assert response.json()["login"] == "testuser"

def test_create_user_duplicate():
    """Тест создания пользователя с дублирующимся логином"""
    # Первый запрос
    client.post("/api/v1/users/", json={
        "login": "duplicate",
        "password": "Valid123",
        "grade": 5
    })
    
    # Второй запрос с тем же логином
    response = client.post("/api/v1/users/", json={
        "login": "duplicate",
        "password": "Valid123",
        "grade": 5
    })
    
    assert response.status_code == 422
    assert "already exists" in response.json()["detail"]

def test_get_user_not_found():
    """Тест получения несуществующего пользователя"""
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404