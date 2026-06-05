# Todo API + Streamlit Dashboard

API REST de lista de tareas construida con **FastAPI + SQLite** y panel de administración con **Streamlit**.

---

## Tecnologías

| Capa | Stack |
|---|---|
| API REST | Python 3.11+, FastAPI, Pydantic v2, SQLite (sin ORM) |
| Frontend | Streamlit |
| Tests | pytest, httpx, TestClient |

---

## Estructura del proyecto

```
todo_api/
├── app/
│   ├── main.py                  # Instancia FastAPI y lifespan
│   ├── database.py              # Conexión SQLite y definición del esquema
│   ├── models.py                # Modelos Pydantic (Create, Update, Response)
│   ├── repositories/
│   │   └── todo_repository.py   # Patrón Repository: todas las operaciones CRUD
│   └── routes/
│       └── todos.py             # 5 endpoints REST (delega en el repositorio)
├── tests/
│   ├── conftest.py              # Fixture TestClient con BD temporal
│   └── test_todos.py            # 19 tests automáticos
├── streamlit_app.py             # Panel web (se comunica con la API via HTTP)
├── seed.py                      # Script para poblar datos de ejemplo
└── requirements.txt
```

### Capas de la arquitectura

| Capa | Archivo | Responsabilidad |
|---|---|---|
| **Entrypoint** | `app/main.py` | Inicializa FastAPI y crea la tabla al arrancar |
| **Rutas** | `app/routes/todos.py` | Recibe peticiones HTTP y delega en el repositorio |
| **Repositorio** | `app/repositories/todo_repository.py` | Acceso a datos: `get_all`, `get_by_id`, `create`, `update`, `delete` |
| **Modelos** | `app/models.py` | Validación de entradas y salidas con Pydantic |
| **Base de datos** | `app/database.py` | Conexión SQLite y DDL (solo infraestructura, sin lógica de negocio) |

---

## Endpoints de la API

| Método | Ruta | Descripción | Status |
|---|---|---|---|
| `GET` | `/api/todos` | Lista todas las tareas. Acepta `?status=pending\|done` | 200 |
| `GET` | `/api/todos/{id}` | Detalle de una tarea | 200 / 404 |
| `POST` | `/api/todos` | Crea una nueva tarea | 201 |
| `PATCH` | `/api/todos/{id}` | Actualiza título, descripción o estado | 200 / 404 |
| `DELETE` | `/api/todos/{id}` | Elimina una tarea | 204 / 404 |

### Esquema de datos

```json
{
  "id": 1,
  "title": "Estudiar FastAPI",
  "description": "Capítulos 4 y 5",
  "status": "pending",
  "created_at": "2026-06-03 20:00:00"
}
```

- `status` solo acepta `"pending"` o `"done"`.
- `title` es obligatorio y no puede ser vacío ni solo espacios.
- Los errores de validación devuelven `422 Unprocessable Entity`.
- Recurso inexistente devuelve `404 Not Found`.

---

## Panel Streamlit

El panel web se comunica con la API exclusivamente via HTTP (librería `requests`). **La API debe estar corriendo** para que el panel funcione.

### Funcionalidades

- **Tarjetas de resumen**: total de tareas, pendientes y completadas.
- **Tabla de tareas**: badges de color (🔴 pendiente / 🟢 completada), título y descripción.
- **Completar tarea**: botón "✓ Listo" visible solo en tareas pendientes.
- **Crear tarea**: formulario expandible con título (obligatorio) y descripción (opcional).
- **Editar tarea**: modal pre-poblado con los datos actuales, permite cambiar título, descripción y estado.
- **Eliminar tarea**: modal de confirmación antes de borrar.

---

## Instalación y uso

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Arrancar la API

```bash
uvicorn app.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`.  
Documentación interactiva (Swagger UI): `http://127.0.0.1:8000/docs`

### 3. (Opcional) Cargar datos de ejemplo

```bash
python seed.py
```

Crea 12 tareas variadas con mezcla de estados pendiente/completada.

### 4. Arrancar el panel Streamlit

```bash
streamlit run streamlit_app.py
```

El panel queda disponible en `http://127.0.0.1:8501`.

---

## Tests

```bash
pytest -v
```

19 tests automáticos que cubren todos los endpoints, incluyendo casos de error (404, 422).  
Usan una base de datos temporal aislada — no tocan `todo.db`.

```
tests/test_todos.py::test_create_valid           PASSED
tests/test_todos.py::test_create_empty_title     PASSED
tests/test_todos.py::test_list_filter_pending    PASSED
tests/test_todos.py::test_get_not_found          PASSED
tests/test_todos.py::test_update_status          PASSED
tests/test_todos.py::test_delete_exists          PASSED
... (19 total)
```

---

## Variables de entorno

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `DATABASE_URL` | `todo.db` | Ruta del archivo SQLite |
| `API_URL` | `http://127.0.0.1:8000/api` | URL base de la API (usada por Streamlit) |
