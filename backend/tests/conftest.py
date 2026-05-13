import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

os.environ["ADMIN_USERNAME"] = "admin_test"
os.environ["ADMIN_PASSWORD"] = "admin_test_password"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "60"

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    test_db = tmp_path_factory.mktemp("db") / "test_vilacafe.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{test_db}"

    import database
    import main

    database.Base.metadata.create_all(bind=database.engine)
    return main.app


@pytest.fixture(autouse=True)
def clean_db(app):
    import database

    database.Base.metadata.drop_all(bind=database.engine)
    database.Base.metadata.create_all(bind=database.engine)
    yield


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def cadastro_payload():
    return {
        "nome": "Participante Teste",
        "instituicao": "Instituicao Teste",
        "email": "participante@example.com",
        "cpf": "000.000.000-00",
        "genero": "Outro",
        "cidade": "Patos de Minas",
        "estado": "MG",
        "pais": "Brasil",
        "toma_cafe_especial": "Sim",
        "quantas_xicaras": "2",
        "lgpd": True,
    }


@pytest.fixture
def admin_credentials():
    return {"username": "admin_test", "password": "admin_test_password"}


@pytest.fixture
def admin_token(client, admin_credentials):
    response = client.post("/api/auth/login", json=admin_credentials)
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def created_cadastro(client, cadastro_payload):
    response = client.post("/api/cadastro", json=cadastro_payload)
    assert response.status_code == 200
    return response.json()
