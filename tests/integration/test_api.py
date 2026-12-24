from datetime import datetime

import pytest

from app.core.exceptions import ExternalServiceTimeoutError
from app.modules.chatbot.client import LLMClient

API = "/api/v1"
PASSWORD = "TestPassword123!"


def check(response, status=200):
    assert response.status_code == status, response.text
    return response.json() if response.content else None


def login(client, email):
    token = check(client.post("/auth/login", json={
        "email": email, "password": PASSWORD,
    }))["access_token"]
    return {"Authorization": f"Bearer {token}"}


def profile(email):
    return dict(email=email, first_name="Test", last_name="Person",
                phone="0600000000", address="Marrakech")


def register(client, email):
    user = check(client.post("/auth/register", json={
        **profile(email), "password": PASSWORD,
    }), 201)
    return user, login(client, email)


def test_auth(client):
    user, sender = register(client, "sender@example.com")
    assert user["role"] == "CLIENT_EXPEDITEUR"
    assert "password_hash" not in user
    assert check(client.get("/auth/me", headers=sender))["id"] == user["id"]
    check(client.post("/auth/register", json={
        **profile("sender@example.com"), "password": PASSWORD}), 409)
    check(client.post("/auth/register", json={
        **profile("new@example.com"), "password": PASSWORD, "role": "GESTIONNAIRE"}), 422)
    for email in ("sender@example.com", "missing@example.com"):
        check(client.post("/auth/login", json={"email": email, "password": "wrong"}), 401)
    for path in ("/auth/me", "/", "/health", "/health/db",
                 *[API + "/" + r for r in ("senders", "recipients", "zones", "drivers", "parcels")]):
        response = client.get(path)
        check(response, 401)
        assert response.headers["www-authenticate"] == "Bearer"
    check(client.get("/auth/me", headers={"Authorization": "Bearer invalid"}), 401)
    check(client.get(API + "/senders", headers=sender), 403)
    check(client.get("/health/db", headers=login(client, "manager@example.com")))


def test_lifecycle_and_isolation(client):
    manager = login(client, "manager@example.com")
    a, sender_a = register(client, "a@example.com")
    b, sender_b = register(client, "b@example.com")
    def post(path, data, headers=manager):
        return check(client.post(API + path, json=data, headers=headers), 201)
    zone = post("/zones", {"name": "Marrakech", "postal_code": "40000"})
    recipient = post("/recipients", profile("recipient@example.com"))
    def driver_account(email):
        driver = post("/drivers", dict(first_name="Driver", last_name="Test",
            phone="0600000000", vehicle="Van", zone_id=zone["id"]))
        request = dict(email=email, password=PASSWORD, driver_id=driver["id"])
        check(client.post("/auth/drivers", json=request, headers=sender_a), 403)
        check(client.post("/auth/drivers", json=request, headers=manager), 201)
        check(client.post("/auth/drivers", json=request, headers=manager), 409)
        # A different email must not bypass the unique driver-account rule.
        check(client.post("/auth/drivers", json={**request, "email": "duplicate-" + email}, headers=manager), 409)
        return driver, login(client, email)
    driver, dh = driver_account("driver@example.com")
    other, oh = driver_account("other@example.com")
    def data(sender):
        return dict(description="Ownership box", weight=2.5, priority="normal",
                    destination_city="Marrakech", sender_id=sender["sender_id"],
                    recipient_id=recipient["id"], zone_id=zone["id"])
    p = post("/parcels", data(a), sender_a)
    q = post("/parcels", data(b), sender_b)
    path = API + "/parcels/" + str(p["id"])
    check(client.post(API + "/parcels", json=data(b), headers=sender_a), 403)
    check(client.post(API + "/parcels", json=data(a), headers=dh), 403)
    check(client.get(path, headers=sender_b), 403)
    assert check(client.get(path, headers=sender_a))["id"] == p["id"]
    assert check(client.get(API + "/parcels", headers=sender_a))["total"] == 1
    check(client.get(API + "/parcels", params={"sender_id": b["sender_id"]}, headers=sender_a), 403)
    check(client.patch(path + "/assign", json={"driver_id": driver["id"]}, headers=sender_a), 403)
    check(client.patch(path + "/assign", json={"driver_id": driver["id"]}, headers=manager))
    assert check(client.get(API + "/parcels", headers=dh))["total"] == 1
    assert check(client.get(API + "/parcels", headers=oh))["total"] == 0
    check(client.get(path, headers=oh), 403)
    check(client.get(API + "/parcels", params={"driver_id": driver["id"]}, headers=oh), 403)
    check(client.patch(path + "/status", json={"status": "collected"}, headers=oh), 403)
    check(client.patch(path + "/status", json={"status": "collected"}, headers=sender_a), 403)
    check(client.patch(path + "/status", json={"status": "delivered"}, headers=dh), 400)
    public_path = f"/public/colis/{p['id']}/statut"
    initial = check(client.get(public_path))
    assert initial["status"] == "created"
    for status in ("collected", "in_stock", "in_transit", "delivered"):
        assert check(client.patch(path + "/status", json={"status": status}, headers=dh))["status"] == status
    final = check(client.get(public_path))
    assert final["status"] == "delivered"
    assert set(final) == {"status", "last_updated", "destination_city"}
    assert datetime.fromisoformat(final["last_updated"]) >= datetime.fromisoformat(initial["last_updated"])
    history = check(client.get(path + "/history", headers=manager))
    assert [h["new_status"] for h in history] == ["created", "collected", "in_stock", "in_transit", "delivered"]
    assert history[0]["old_status"] is None
    check(client.get(path + "/history", headers=sender_a), 403)
    filters = check(client.get(API + "/parcels", params={
        "status": "delivered", "zone_id": zone["id"], "search": "Ownership", "size": 1}, headers=manager))
    assert filters["total"] == 1 and filters["items"][0]["id"] == p["id"]
    pages = check(client.get(API + "/parcels", params={"size": 1, "order": "desc"}, headers=manager))
    assert pages["pages"] == 2 and pages["items"][0]["id"] == q["id"]
    qpath = API + "/parcels/" + str(q["id"])
    check(client.put(qpath, json={**data(b), "description": "Edited"}, headers=manager))
    check(client.delete(qpath, headers=manager), 204)
    check(client.get(f"/public/colis/{q['id']}/statut"), 404)
    check(client.get("/public/colis/999999/statut"), 404)


def test_crud(client):
    manager = login(client, "manager@example.com")
    zone = check(client.post(API + "/zones", headers=manager,
        json={"name": "Test", "postal_code": "10000"}), 201)
    resources = [
        ("senders", profile("s@example.com")),
        ("recipients", profile("r@example.com")),
        ("drivers", dict(first_name="Test", last_name="Driver", phone="0600000000", vehicle="Van", zone_id=zone["id"])),
        ("zones", dict(name="Other", postal_code="20000")),
    ]
    for resource, data in resources:
        base = API + "/" + resource
        result = check(client.post(base, json=data, headers=manager), 201)
        path = base + "/" + str(result["id"])
        assert check(client.get(path, headers=manager))["id"] == result["id"]
        assert check(client.get(base, headers=manager))["total"] >= 1
        check(client.put(path, json=data, headers=manager))
        check(client.delete(path, headers=manager), 204)
        check(client.get(path, headers=manager), 404)


def test_public_chatbot(client, monkeypatch):
    async def generate(self, messages):
        assert messages[-1]["content"] == "What is collected?"
        return {"model": "test-model", "choices": [
            {"message": {"content": "The parcel was collected."}}]}
    monkeypatch.setattr(LLMClient, "generate", generate)
    path = API + "/chatbot/chat"
    assert check(client.post(path, json={"message": "What is collected?"}))["model"] == "test-model"
    async def timeout(self, messages):
        raise ExternalServiceTimeoutError("Timed out")
    monkeypatch.setattr(LLMClient, "generate", timeout)
    check(client.post(path, json={"message": "Question"}), 504)


def test_invalid_credentials_and_inactive_account(client):
    from datetime import UTC, timedelta
    import jwt
    from app.core.config import settings
    from app.core.database import SessionLocal
    from app.modules.auth.model import User

    user, headers = register(client, "inactive@example.com")
    now = datetime.now(UTC)
    for secret, expires in (
        (settings.JWT_SECRET_KEY.get_secret_value(), now - timedelta(seconds=5)),
        ("forged-token-key-12345678901234567890", now + timedelta(minutes=5)),
    ):
        token = jwt.encode({"sub": str(user["id"]), "role": user["role"], "exp": expires},
                           secret, algorithm="HS256")
        check(client.get("/auth/me", headers={"Authorization": f"Bearer {token}"}), 401)
    with SessionLocal() as db:
        db.get(User, user["id"]).is_active = False
        db.commit()
    check(client.get("/auth/me", headers=headers), 401)
    check(client.post("/auth/login", json={"email": "inactive@example.com", "password": PASSWORD}), 401)


def test_business_errors(client):
    manager = login(client, "manager@example.com")
    user, sender = register(client, "owner@example.com")
    def post(path, data, status=201):
        return check(client.post(API + path, json=data, headers=manager), status)
    zone = post("/zones", {"name": "Marrakech", "postal_code": "40000"})
    other_zone = post("/zones", {"name": "Rabat", "postal_code": "10000"})
    post("/drivers", dict(first_name="Driver", last_name="Missing zone",
         phone="0600000000", vehicle="Van", zone_id=999999), 404)
    driver = post("/drivers", dict(first_name="Driver", last_name="Other zone",
         phone="0600000000", vehicle="Van", zone_id=other_zone["id"]))
    recipient = post("/recipients", profile("recipient@example.com"))
    payload = dict(description="Test box", weight=1, destination_city="Marrakech",
                   sender_id=user["sender_id"], recipient_id=recipient["id"], zone_id=zone["id"])
    for field in ("sender_id", "recipient_id", "zone_id"):
        post("/parcels", {**payload, field: 999999}, 404)
    parcel = post("/parcels", payload)
    path = API + "/parcels/" + str(parcel["id"])
    check(client.patch(path + "/status", json={"status": "collected"}, headers=manager), 400)
    check(client.patch(path + "/assign", json={"driver_id": 999999}, headers=manager), 404)
    check(client.patch(path + "/assign", json={"driver_id": driver["id"]}, headers=manager), 400)
    check(client.delete(API + "/zones/" + str(zone["id"]), headers=manager), 409)
    check(client.delete(API + "/recipients/" + str(recipient["id"]), headers=manager), 409)
    check(client.delete(API + "/senders/" + str(user["sender_id"]), headers=manager), 409)
    check(client.get(API + "/parcels/999999", headers=sender), 404)
