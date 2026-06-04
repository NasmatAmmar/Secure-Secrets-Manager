def test_register_and_login_success(client):
    register_response = client.post(
        "/register", json={"email": "john@example.com", "password": "Passw0rd!"}
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/login", json={"email": "john@example.com", "password": "Passw0rd!"}
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.get_json()


def test_register_rejects_weak_password(client):
    response = client.post("/register", json={"email": "john@example.com", "password": "123"})
    assert response.status_code == 400
