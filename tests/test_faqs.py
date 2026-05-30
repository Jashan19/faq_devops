"""
Tests for FAQ Management System
Run with: pytest tests/ -v
"""
import os
import tempfile
import pytest

# Use a temp file so all connections share state
_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_db.close()
os.environ["DB_PATH"] = _db.name
os.environ["ADMIN_API_KEY"] = "admin123"

from fastapi.testclient import TestClient
from app.main import app
from app.database import init_db

init_db()
client = TestClient(app)

ADMIN = {"x-api-key": "testkey"}
WRONG = {"x-api-key": "wrongkey"}


# ── Root & health ─────────────────────────────────────────────────────────────

def test_root():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["message"] == "FAQ Management System"


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# ── Public read ───────────────────────────────────────────────────────────────

def test_list_faqs():
    r = client.get("/faqs")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 3          # seeded data


def test_get_faq():
    r = client.get("/faqs/1")
    assert r.status_code == 200
    faq = r.json()
    assert "question" in faq
    assert "answer" in faq


def test_get_faq_not_found():
    r = client.get("/faqs/999999")
    assert r.status_code == 404


def test_list_categories():
    r = client.get("/faqs/categories")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_filter_by_category():
    r = client.get("/faqs?category=Tools")
    assert r.status_code == 200
    faqs = r.json()
    for faq in faqs:
        assert faq["category"] == "Tools"


# ── Admin create ──────────────────────────────────────────────────────────────

def test_create_faq():
    r = client.post("/faqs", headers=ADMIN, json={
        "question": "What is pytest?",
        "answer":   "pytest is a testing framework for Python.",
        "category": "Testing",
    })
    assert r.status_code == 201
    data = r.json()
    assert data["id"] is not None
    assert data["question"] == "What is pytest?"


def test_create_faq_unauthorized():
    r = client.post("/faqs", headers=WRONG, json={
        "question": "Should fail?",
        "answer":   "Yes it should.",
    })
    assert r.status_code == 401


def test_create_faq_no_key():
    r = client.post("/faqs", json={
        "question": "No key provided?",
        "answer":   "Should fail.",
    })
    assert r.status_code == 422    # missing required header


def test_create_faq_short_question():
    r = client.post("/faqs", headers=ADMIN, json={
        "question": "Hi?",
        "answer":   "Too short question.",
    })
    assert r.status_code == 422


# ── Admin update ──────────────────────────────────────────────────────────────

def test_update_faq():
    # Create one first
    create = client.post("/faqs", headers=ADMIN, json={
        "question": "Original question text here?",
        "answer":   "Original answer text here.",
    })
    faq_id = create.json()["id"]

    r = client.put(f"/faqs/{faq_id}", headers=ADMIN, json={
        "answer": "Updated answer text here.",
    })
    assert r.status_code == 200
    assert r.json()["answer"] == "Updated answer text here."


def test_update_faq_not_found():
    r = client.put("/faqs/999999", headers=ADMIN, json={"answer": "Does not exist."})
    assert r.status_code == 404


def test_update_faq_unauthorized():
    r = client.put("/faqs/1", headers=WRONG, json={"answer": "Hacked."})
    assert r.status_code == 401


# ── Admin delete ──────────────────────────────────────────────────────────────

def test_delete_faq():
    create = client.post("/faqs", headers=ADMIN, json={
        "question": "This FAQ will be deleted soon?",
        "answer":   "Yes it will be deleted.",
    })
    faq_id = create.json()["id"]

    r = client.delete(f"/faqs/{faq_id}", headers=ADMIN)
    assert r.status_code == 204

    check = client.get(f"/faqs/{faq_id}")
    assert check.status_code == 404


def test_delete_faq_not_found():
    r = client.delete("/faqs/999999", headers=ADMIN)
    assert r.status_code == 404


def test_delete_faq_unauthorized():
    r = client.delete("/faqs/1", headers=WRONG)
    assert r.status_code == 401
