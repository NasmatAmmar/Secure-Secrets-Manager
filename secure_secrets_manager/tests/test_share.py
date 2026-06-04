def test_share_token_one_time_use(client, auth_header):
    create_secret = client.post(
        "/secrets",
        headers=auth_header,
        json={"name": "db-password", "value": "p@ssw0rd!"},
    )
    secret_id = create_secret.get_json()["id"]

    share_response = client.post(f"/secrets/{secret_id}/share", headers=auth_header)
    assert share_response.status_code == 201
    token = share_response.get_json()["token"]

    first_use = client.get(f"/share/{token}")
    assert first_use.status_code == 200
    assert first_use.get_json()["value"] == "p@ssw0rd!"

    second_use = client.get(f"/share/{token}")
    assert second_use.status_code == 410
