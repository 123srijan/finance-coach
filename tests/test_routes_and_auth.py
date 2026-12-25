def test_public_pages_and_analytics_isolation(client):
    home = client.get("/")
    assert home.status_code == 200
    assert b"analytics.js" in home.data

    privacy = client.get("/privacy")
    assert privacy.status_code == 200
    assert b"G-F8DYQ3PRBH" in privacy.data


def test_google_auth_unavailable_notice_when_unconfigured(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"not configured on this server yet" in resp.data


def test_register_login_dashboard_and_no_ga4_on_private_pages(client):
    reg = client.post(
        "/register",
        data={"name": "Test User", "email": "test@example.com", "password": "password123"},
        follow_redirects=True,
    )
    assert reg.status_code == 200
    assert b"analytics.js" not in reg.data
    assert b"Dashboard" in reg.data


def test_transaction_budget_goal_and_settings_flow(client):
    client.post("/register", data={"name": "A", "email": "a@example.com", "password": "password123"})

    tx = client.post(
        "/transactions/",
        data={"tx_type": "income", "category": "Salary", "amount": "10000", "tx_date": "2026-12-01", "description": "Pay"},
        follow_redirects=True,
    )
    assert tx.status_code == 200
    assert b"10000.00" in tx.data

    csv_resp = client.get("/transactions/export.csv")
    assert csv_resp.status_code == 200
    assert b"Date,Type,Category,Description,Amount" in csv_resp.data

    settings_resp = client.post(
        "/settings/",
        data={"theme": "dark", "language": "hi", "currency": "USD"},
        follow_redirects=True,
    )
    assert settings_resp.status_code == 200
    assert b'data-theme-pref="dark"' in settings_resp.data
