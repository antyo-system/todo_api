import os
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_todo.db"
os.environ["JWT_SECRET"] = "testsecret"

from app.main import app  # noqa: E402

client = TestClient(app)


def test_register_and_login():
    r = client.post("/register", json={"name": "John", "email": "john@doe.com", "password": "password"})
    assert r.status_code in (200, 409)

    r2 = client.post("/login", json={"email": "john@doe.com", "password": "password"})
    assert r2.status_code == 200
    assert "token" in r2.json()
