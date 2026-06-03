import pytest


# ── POST /api/todos ──────────────────────────────────────────────────────────

def test_create_valid(client):
    resp = client.post("/api/todos", json={"title": "Comprar leche"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Comprar leche"
    assert data["status"] == "pending"
    assert data["description"] is None
    assert "id" in data
    assert "created_at" in data


def test_create_with_description(client):
    resp = client.post(
        "/api/todos",
        json={"title": "Estudiar FastAPI", "description": "Capitulo 3"},
    )
    assert resp.status_code == 201
    assert resp.json()["description"] == "Capitulo 3"


def test_create_empty_title(client):
    resp = client.post("/api/todos", json={"title": ""})
    assert resp.status_code == 422


def test_create_whitespace_title(client):
    resp = client.post("/api/todos", json={"title": "   "})
    assert resp.status_code == 422


def test_create_missing_title(client):
    resp = client.post("/api/todos", json={"description": "sin titulo"})
    assert resp.status_code == 422


# ── GET /api/todos ───────────────────────────────────────────────────────────

def test_list_all(client):
    resp = client.get("/api/todos")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


def test_list_filter_pending(client):
    resp = client.get("/api/todos?status=pending")
    assert resp.status_code == 200
    todos = resp.json()
    assert all(t["status"] == "pending" for t in todos)


def test_list_filter_done(client):
    # Crear una tarea y marcarla como done
    created = client.post("/api/todos", json={"title": "Tarea done"}).json()
    client.patch(f"/api/todos/{created['id']}", json={"status": "done"})

    resp = client.get("/api/todos?status=done")
    assert resp.status_code == 200
    todos = resp.json()
    assert all(t["status"] == "done" for t in todos)
    assert len(todos) >= 1


def test_list_filter_invalid(client):
    resp = client.get("/api/todos?status=invalido")
    assert resp.status_code == 422


# ── GET /api/todos/{id} ──────────────────────────────────────────────────────

def test_get_exists(client):
    created = client.post("/api/todos", json={"title": "Detalle test"}).json()
    resp = client.get(f"/api/todos/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]
    assert resp.json()["title"] == "Detalle test"


def test_get_not_found(client):
    resp = client.get("/api/todos/9999")
    assert resp.status_code == 404


# ── PATCH /api/todos/{id} ────────────────────────────────────────────────────

def test_update_status(client):
    created = client.post("/api/todos", json={"title": "Por actualizar"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"status": "done"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_update_title(client):
    created = client.post("/api/todos", json={"title": "Titulo viejo"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"title": "Titulo nuevo"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "Titulo nuevo"


def test_update_not_found(client):
    resp = client.patch("/api/todos/9999", json={"status": "done"})
    assert resp.status_code == 404


def test_update_invalid_status(client):
    created = client.post("/api/todos", json={"title": "Status invalido"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={"status": "invalid"})
    assert resp.status_code == 422


def test_update_no_fields(client):
    created = client.post("/api/todos", json={"title": "Sin campos"}).json()
    resp = client.patch(f"/api/todos/{created['id']}", json={})
    assert resp.status_code == 422


# ── DELETE /api/todos/{id} ───────────────────────────────────────────────────

def test_delete_exists(client):
    created = client.post("/api/todos", json={"title": "Para borrar"}).json()
    resp = client.delete(f"/api/todos/{created['id']}")
    assert resp.status_code == 204


def test_delete_not_found(client):
    resp = client.delete("/api/todos/9999")
    assert resp.status_code == 404


def test_delete_then_get(client):
    created = client.post("/api/todos", json={"title": "Borrar y buscar"}).json()
    client.delete(f"/api/todos/{created['id']}")
    resp = client.get(f"/api/todos/{created['id']}")
    assert resp.status_code == 404
