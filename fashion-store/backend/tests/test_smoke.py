def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["ui"] == "flask-jinja"


def test_home_ok(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Swaga" in resp.data or b"swaga" in resp.data.lower()


def test_catalog_ok(client):
    resp = client.get("/catalog")
    assert resp.status_code == 200


def test_admin_requires_login(client):
    resp = client.get("/admin", follow_redirects=False)
    assert resp.status_code in (302, 401, 403)


def test_login_page(client):
    resp = client.get("/login")
    assert resp.status_code == 200
