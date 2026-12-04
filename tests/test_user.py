from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)

# Существующие пользователи
users = [
    {
        'id': 1,
        'name': 'Ivan Ivanov',
        'email': 'i.i.ivanov@mail.com',
    },
    {
        'id': 2,
        'name': 'Petr Petrov',
        'email': 'p.p.petrov@mail.com',
    }
]

def test_get_existed_user():
    '''Получение существующего пользователя'''
    response = client.get("/api/v1/user", params={'email': users[0]['email']})
    assert response.status_code == 200
    assert response.json() == users[0]

def test_get_unexisted_user():
    '''Получение несуществующего пользователя'''
    response = client.get("/api/v1/user", params={'email': 'nonexistent@mail.com'})
    assert response.status_code == 404
    assert response.json()['detail'] == "User not found"

def test_create_user_with_valid_email():
    '''Создание пользователя с уникальной почтой'''
    payload = {'name': 'Dmitry Marchenkov', 'email': 'd.m.marchenkov@mail.com'}
    response = client.post("/api/v1/user", json=payload)
    assert response.status_code == 201
    assert isinstance(response.json(), int)
    # Созданный пользователь теперь доступен через GET
    check = client.get("/api/v1/user", params={'email': payload['email']})
    assert check.status_code == 200
    assert check.json()['name'] == payload['name']
    assert check.json()['email'] == payload['email']

def test_create_user_with_invalid_email():
    '''Создание пользователя с почтой, которую использует другой пользователь'''
    payload = {'name': 'Fake Ivan', 'email': users[0]['email']}
    response = client.post("/api/v1/user", json=payload)
    assert response.status_code == 409
    assert response.json()['detail'] == "User with this email already exists"

def test_delete_user():
    '''Удаление пользователя'''
    response = client.delete("/api/v1/user", params={'email': users[1]['email']})
    assert response.status_code == 204
    # После удаления пользователь не находится
    check = client.get("/api/v1/user", params={'email': users[1]['email']})
    assert check.status_code == 404
