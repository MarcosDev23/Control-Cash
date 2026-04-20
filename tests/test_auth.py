def test_login_page_loads(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"ControlCash" in response.data


def test_admin_login(client):
    response = client.post(
        "/login",
        data={"email": "admin@test.com", "password": "123456"},
        follow_redirects=True
    )
    assert response.status_code == 200