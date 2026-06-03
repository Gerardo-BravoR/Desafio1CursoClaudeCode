import sys
import requests

API_URL = "http://127.0.0.1:8000/api"

TASKS = [
    {
        "title": "Revisar correos del trabajo",
        "description": "Responder los pendientes de la semana y archivar los resueltos",
    },
    {
        "title": "Comprar víveres",
        "description": "Leche, huevos, pan, frutas y verduras para la semana",
    },
    {
        "title": "Estudiar FastAPI",
        "description": "Completar los módulos de autenticación y manejo de archivos",
    },
    {
        "title": "Llamar al médico",
        "description": "Agendar cita de revisión anual",
    },
    {
        "title": "Limpiar el escritorio",
        "description": None,
    },
    {
        "title": "Preparar presentación del proyecto",
        "description": "Slides para la reunión del viernes con el equipo de producto",
    },
    {
        "title": "Pagar factura de internet",
        "description": None,
    },
    {
        "title": "Leer libro de arquitectura de software",
        "description": "Capítulos 4 y 5 sobre patrones de diseño",
    },
    {
        "title": "Actualizar CV",
        "description": "Agregar experiencia reciente y nuevas habilidades técnicas",
    },
    {
        "title": "Hacer ejercicio",
        "description": "30 minutos de cardio y rutina de fuerza",
    },
    {
        "title": "Organizar fotos del viaje",
        "description": "Seleccionar las mejores y crear un álbum",
    },
    {
        "title": "Configurar entorno de desarrollo",
        "description": "Instalar extensiones de VS Code y ajustar atajos de teclado",
    },
]

# IDs de las tareas (índice base-0) que se marcarán como completadas
DONE_INDICES = {1, 2, 4, 6, 9}


def main():
    try:
        requests.get(f"{API_URL}/todos", timeout=3)
    except requests.ConnectionError:
        print("ERROR: La API no está corriendo.")
        print("Arranca primero con: uvicorn app.main:app --reload")
        sys.exit(1)

    created = []
    for task in TASKS:
        resp = requests.post(f"{API_URL}/todos", json=task, timeout=5)
        resp.raise_for_status()
        created.append(resp.json())
        print(f"  [OK] Creada: {task['title']}")

    done_count = 0
    for idx in DONE_INDICES:
        todo = created[idx]
        resp = requests.patch(
            f"{API_URL}/todos/{todo['id']}",
            json={"status": "done"},
            timeout=5,
        )
        resp.raise_for_status()
        done_count += 1
        print(f"  [DONE] Completada: {todo['title']}")

    print(f"\nResumen: {len(created)} tareas creadas, {done_count} marcadas como completadas.")


if __name__ == "__main__":
    main()
