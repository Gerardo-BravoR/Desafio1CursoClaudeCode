import os

import pytest


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    db_path = str(tmp_path_factory.mktemp("data") / "test.db")
    os.environ["DATABASE_URL"] = db_path

    # Importar después de setear DATABASE_URL para que database.py lo lea
    import app.database as db_module
    from app.main import app

    db_module.DATABASE_URL = db_path
    db_module.create_table()

    from fastapi.testclient import TestClient

    with TestClient(app) as c:
        yield c
