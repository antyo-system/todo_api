import os
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test_todo.db"
os.environ["JWT_SECRET"] = "testsecret"

from app.main import app  # noqa: E402

client = TestClient(app)


def get_token():
    client.post("/register", json={"name": "A", "email": "a@a.com", "password": "password"})
    r = client.post("/login", json={"email": "a@a.com", "password": "password"})
    return r.json()["token"]


def test_todos_flow():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    c = client.post("/todos", json={"title": "Buy groceries", "description": "milk"}, headers=headers)
    assert c.status_code == 200
    todo_id = c.json()["id"]

    l = client.get("/todos?page=1&limit=10", headers=headers)
    assert l.status_code == 200
    assert "data" in l.json()

    u = client.put(f"/todos/{todo_id}", json={"description": "milk, eggs", "is_done": True}, headers=headers)
    assert u.status_code == 200
    assert u.json()["is_done"] is True

    d = client.delete(f"/todos/{todo_id}", headers=headers)
    assert d.status_code == 204
