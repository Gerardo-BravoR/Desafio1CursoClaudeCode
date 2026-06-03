import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api")

st.set_page_config(page_title="Todo List", page_icon="📋", layout="wide")


# ── Capa de acceso a la API ───────────────────────────────────────────────────

def _handle(resp: requests.Response):
    if resp.status_code >= 400:
        st.error(f"Error de la API ({resp.status_code}): {resp.text}")
        st.stop()
    return resp


def get_todos(status: str | None = None) -> list[dict]:
    params = {"status": status} if status else {}
    resp = _handle(requests.get(f"{API_URL}/todos", params=params, timeout=5))
    return resp.json()


def create_todo(title: str, description: str | None) -> dict:
    payload = {"title": title}
    if description:
        payload["description"] = description
    resp = _handle(requests.post(f"{API_URL}/todos", json=payload, timeout=5))
    return resp.json()


def update_todo(todo_id: int, **fields) -> dict:
    resp = _handle(requests.patch(f"{API_URL}/todos/{todo_id}", json=fields, timeout=5))
    return resp.json()


def delete_todo(todo_id: int) -> None:
    _handle(requests.delete(f"{API_URL}/todos/{todo_id}", timeout=5))


# ── Dialogs ───────────────────────────────────────────────────────────────────

@st.dialog("🗑️ Confirmar eliminación")
def confirm_delete(todo: dict):
    st.warning(
        f"¿Eliminar **\"{todo['title']}\"**? Esta acción no se puede deshacer.",
        icon="⚠️",
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Eliminar", type="primary", use_container_width=True):
            delete_todo(todo["id"])
            st.rerun()
    with col2:
        if st.button("Cancelar", use_container_width=True):
            st.rerun()


@st.dialog("✏️ Editar tarea")
def edit_todo_form(todo: dict):
    with st.form("edit_form"):
        new_title = st.text_input("Título", value=todo["title"])
        new_desc = st.text_area("Descripción", value=todo["description"] or "")
        new_status = st.selectbox(
            "Estado",
            options=["pending", "done"],
            index=0 if todo["status"] == "pending" else 1,
            format_func=lambda s: "⏳ Pendiente" if s == "pending" else "✅ Completada",
        )
        col1, col2 = st.columns(2)
        with col1:
            save = st.form_submit_button("Guardar", type="primary", use_container_width=True)
        with col2:
            cancel = st.form_submit_button("Cancelar", use_container_width=True)

    if save:
        if not new_title.strip():
            st.warning("El título no puede estar vacío.")
        else:
            fields: dict = {}
            if new_title.strip() != todo["title"]:
                fields["title"] = new_title.strip()
            if (new_desc.strip() or None) != todo["description"]:
                fields["description"] = new_desc.strip() or None
            if new_status != todo["status"]:
                fields["status"] = new_status
            if fields:
                update_todo(todo["id"], **fields)
            st.rerun()

    if cancel:
        st.rerun()


# ── Helpers visuales ─────────────────────────────────────────────────────────

def status_badge(status: str) -> str:
    if status == "pending":
        return (
            '<span style="background:#ff4b4b;color:white;padding:3px 10px;'
            'border-radius:12px;font-size:0.82em;font-weight:600">'
            "⏳ Pendiente</span>"
        )
    return (
        '<span style="background:#21c354;color:white;padding:3px 10px;'
        'border-radius:12px;font-size:0.82em;font-weight:600">'
        "✅ Completada</span>"
    )


# ── Layout principal ──────────────────────────────────────────────────────────

st.title("📋 Todo List")

# Cargar datos
try:
    todos = get_todos()
except requests.ConnectionError:
    st.error(
        "No se puede conectar con la API. "
        "Asegúrate de que esté corriendo con:\n\n"
        "```\nuvicorn app.main:app --reload\n```"
    )
    st.stop()

# ── Tarjetas de resumen ───────────────────────────────────────────────────────
total = len(todos)
pending_count = sum(1 for t in todos if t["status"] == "pending")
done_count = total - pending_count

c1, c2, c3 = st.columns(3)
c1.metric("📌 Total de tareas", total)
c2.metric("⏳ Pendientes", pending_count)
c3.metric("✅ Completadas", done_count)

st.divider()

# ── Formulario de creación ────────────────────────────────────────────────────
with st.expander("➕ Nueva tarea", expanded=False):
    with st.form("create_form", clear_on_submit=True):
        new_title = st.text_input("Título *")
        new_desc = st.text_area("Descripción (opcional)", height=80)
        submitted = st.form_submit_button("Crear tarea", type="primary")

    if submitted:
        if not new_title.strip():
            st.warning("El título es obligatorio.")
        else:
            create_todo(new_title.strip(), new_desc.strip() or None)
            st.success("Tarea creada.")
            st.rerun()

st.divider()

# ── Tabla de tareas ───────────────────────────────────────────────────────────
if not todos:
    st.info("No hay tareas registradas. ¡Crea la primera!")
else:
    # Cabecera
    h1, h2, h3, h4, h5, h6 = st.columns([1.4, 2.8, 3, 1, 0.7, 0.7])
    h1.markdown("**Estado**")
    h2.markdown("**Título**")
    h3.markdown("**Descripción**")
    h4.markdown("**Completar**")
    h5.markdown("**Editar**")
    h6.markdown("**Eliminar**")

    st.divider()

    for todo in todos:
        c1, c2, c3, c4, c5, c6 = st.columns([1.4, 2.8, 3, 1, 0.7, 0.7])

        with c1:
            st.markdown(status_badge(todo["status"]), unsafe_allow_html=True)
        with c2:
            st.write(todo["title"])
        with c3:
            st.write(todo["description"] or "—")
        with c4:
            if todo["status"] == "pending":
                if st.button("✓ Listo", key=f"done_{todo['id']}"):
                    update_todo(todo["id"], status="done")
                    st.rerun()
        with c5:
            if st.button("✏️", key=f"edit_{todo['id']}", help="Editar tarea"):
                edit_todo_form(todo)
        with c6:
            if st.button("🗑️", key=f"del_{todo['id']}", help="Eliminar tarea"):
                confirm_delete(todo)

        st.divider()
