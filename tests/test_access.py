def login(client, email, password):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True
    )


def test_visualizador_cannot_access_users(client):
    login(client, "viewer@test.com", "123456")
    response = client.get("/settings/users/", follow_redirects=True)

    assert response.status_code == 200

    page = response.get_data(as_text=True)
    assert "Você não tem permissão" in page or "dashboard" in page


def test_admin_can_access_users(client):
    login(client, "admin@test.com", "123456")
    response = client.get("/settings/users/")

    assert response.status_code == 200