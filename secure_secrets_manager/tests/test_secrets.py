def test_secret_crud_flow(client, auth_header):
    create_response = client.post(
        "/secrets",
        headers=auth_header,
        json={
            "name": "stripe-api-key",
            "value": "sk_live_123",
            "description": "prod key",
            "tags": "payments,prod",
        },
    )
    assert create_response.status_code == 201
    secret_id = create_response.get_json()["id"]

    get_response = client.get(f"/secrets/{secret_id}", headers=auth_header)
    assert get_response.status_code == 200
    assert get_response.get_json()["value"] == "sk_live_123"

    update_response = client.put(
        f"/secrets/{secret_id}", headers=auth_header, json={"description": "rotated soon"}
    )
    assert update_response.status_code == 200

    list_response = client.get("/secrets", headers=auth_header)
    assert list_response.status_code == 200
    assert len(list_response.get_json()["items"]) == 1

    delete_response = client.delete(f"/secrets/{secret_id}", headers=auth_header)
    assert delete_response.status_code == 200


def test_secret_requires_auth(client):
    response = client.get("/secrets")
    assert response.status_code == 401


def test_delete_secret_with_share_token_succeeds(client, auth_header):
    create_response = client.post(
        "/secrets",
        headers=auth_header,
        json={"name": "temp-secret", "value": "v1"},
    )
    assert create_response.status_code == 201
    secret_id = create_response.get_json()["id"]

    share_response = client.post(f"/secrets/{secret_id}/share", headers=auth_header)
    assert share_response.status_code == 201

    delete_response = client.delete(f"/secrets/{secret_id}", headers=auth_header)
    assert delete_response.status_code == 200
