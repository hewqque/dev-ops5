import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.fake_db.database import Database
import src.fake_db.database as db_module

client = TestClient(app)

users = [
    {'id': 1, 'name': 'Ivan Ivanov', 'email': 'i.i.ivanov@mail.com'},
    {'id': 2, 'name': 'Petr Petrov', 'email': 'p.p.petrov@mail.com'},
]


@pytest.fixture(autouse=True)
def reset_db():
    """Пересоздаём БД перед каждым тестом."""
    db_module.db = Database()
    yield


def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]


def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    response = client.get("/api/v1/user", params={'email': 'no.such@mail.com'})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    payload = {'name': 'Sergey Sergeev', 'email': 's.s.sergeev@mail.com'}
    response = client.post("/api/v1/user", json=payload)

    assert response.status_code == 201
    assert response.json() == 3

    check = client.get("/api/v1/user", params={'email': payload['email']})
    assert check.status_code == 200
    assert check.json() == {'id': 3, **payload}


def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    payload = {'name': 'Duplicate', 'email': users[0]['email']}
    response = client.post("/api/v1/user", json=payload)

    assert response.status_code == 409
    assert response.json() == {"detail": "User with this email already exists"}


def test_delete_user():
    '''Удаление пользователя'''
    email = users[0]['email']

    response = client.delete("/api/v1/user", params={'email': email})
    assert response.status_code == 204

    check = client.get("/api/v1/user", params={'email': email})
    assert check.status_code == 404
    assert check.json() == {"detail": "User not found"}
