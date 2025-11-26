from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_user_success():
    """Тест успешного создания пользователя"""
    response = client.post("/api/v1/users/registration", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })
    assert response.status_code == 201
    assert "testuser" == response.json()["user"]["login"]


def test_authenticate_user_success():
    """Тест успешной авторизации"""
    response = client.post("/api/v1/users/registration", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })

    response = client.post("/api/v1/users/authorization", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })
    assert response.status_code == 200
    assert "testuser" == response.json()["user"]["login"]


def test_authenticate_wrong_login():
    """Тест авторизации по неправильному логину"""
    response = client.post("/api/v1/users/registration", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })

    response = client.post("/api/v1/users/authorization", json={
        "login": "testusdasda",
        "password": "Valid123",
        "grade": 5
    })
    assert response.status_code == 401
    assert "Invalid login" in response.json()["message"]


def test_authenticate_wrong_password():
    """Тест авторизации по неправильному паролю"""
    response = client.post("/api/v1/users/registration", json={
        "login": "testuser",
        "password": "Valid123",
        "grade": 5
    })

    response = client.post("/api/v1/users/authorization", json={
        "login": "testuser",
        "password": "Valid12322",
        "grade": 5
    })
    assert response.status_code == 401
    assert "Invalid password" in response.json()["message"]


def test_create_user_duplicate():
    """Тест создания пользователя с дублирующимся логином"""
    client.post("/api/v1/users/registration", json={
        "login": "duplicate",
        "password": "Valid123",
        "grade": 5
    })
    
    response = client.post("/api/v1/users/registration", json={
        "login": "duplicate",
        "password": "Valid123",
        "grade": 5
    })
    
    assert response.status_code == 409
    assert "already exists" in response.json()["message"]

def test_get_user_not_found():
    """Тест получения несуществующего пользователя"""
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404