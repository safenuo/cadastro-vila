def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_public_cadastro_with_valid_data_saves_and_generates_credential(client, cadastro_payload):
    cadastro_payload = {**cadastro_payload, "email": "  PARTICIPANTE@EXAMPLE.COM  "}
    response = client.post("/api/cadastro", json=cadastro_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["id"] > 0
    assert data["nome"] == cadastro_payload["nome"]
    assert data["email"] == "participante@example.com"
    assert data["credencial_impressa"] is False
    assert data["aceitou_lgpd"] is True
    assert data["lgpd_aceite_em"] is not None
    assert data["sigla"] == ""

    from database import SessionLocal
    from models import Cadastro

    db = SessionLocal()
    try:
        cadastro = db.query(Cadastro).filter(Cadastro.email == "participante@example.com").one()
        assert cadastro.credencial_png
        assert cadastro.credencial_png.startswith(b"\x89PNG")
    finally:
        db.close()


def test_public_cadastro_duplicate_email_returns_conflict(client, cadastro_payload):
    first_response = client.post("/api/cadastro", json=cadastro_payload)
    duplicate_response = client.post("/api/cadastro", json={**cadastro_payload, "email": "PARTICIPANTE@EXAMPLE.COM"})

    assert first_response.status_code == 200
    assert duplicate_response.status_code == 409


def test_public_cadastro_invalid_payload_returns_422(client, cadastro_payload):
    invalid_payload = cadastro_payload.copy()
    invalid_payload.pop("nome")

    response = client.post("/api/cadastro", json=invalid_payload)

    assert response.status_code == 422


def test_public_cadastro_rejects_invalid_email(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "email": "email-invalido"})

    assert response.status_code == 422


def test_public_cadastro_rejects_blank_required_fields(client, cadastro_payload):
    required_fields = [
        "nome",
        "instituicao",
        "genero",
        "cidade",
        "pais",
        "toma_cafe_especial",
    ]

    for field in required_fields:
        response = client.post("/api/cadastro", json={**cadastro_payload, field: "   "})
        assert response.status_code == 422


def test_public_cadastro_allows_empty_cpf(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "cpf": ""})

    assert response.status_code == 200
    assert response.json()["cpf"] == ""


def test_public_cadastro_saves_optional_sigla(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "email": "sigla@example.com", "sigla": "  ufu  "})

    assert response.status_code == 200
    assert response.json()["sigla"] == "ufu"


def test_public_cadastro_rejects_brasil_without_estado(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "pais": " Brasil ", "estado": ""})

    assert response.status_code == 422


def test_public_cadastro_rejects_brasil_with_invalid_estado(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "pais": "Brasil", "estado": "Estado Invalido"})

    assert response.status_code == 400


def test_public_cadastro_normalizes_lowercase_brasil(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "pais": "brasil", "estado": "MG"})

    assert response.status_code == 200
    assert response.json()["pais"] == "Brasil"


def test_public_cadastro_normalizes_brazil_alias(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "pais": "Brazil", "estado": "MG"})

    assert response.status_code == 200
    assert response.json()["pais"] == "Brasil"


def test_public_cadastro_rejects_unknown_country(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "pais": "Brazilll", "estado": "MG"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Selecione um país válido."


def test_public_cadastro_normalizes_italia_alias(client, cadastro_payload):
    response = client.post(
        "/api/cadastro",
        json={**cadastro_payload, "email": "italia@example.com", "pais": "Italia", "estado": ""},
    )

    assert response.status_code == 200
    assert response.json()["pais"] == "Itália"


def test_public_cadastro_allows_foreign_country_without_estado(client, cadastro_payload):
    response = client.post(
        "/api/cadastro",
        json={**cadastro_payload, "email": "roma@example.com", "pais": "Itália", "estado": ""},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["pais"] == "Itália"
    assert data["estado"] == ""


def test_public_cadastro_allows_empty_quantas_xicaras(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "quantas_xicaras": ""})

    assert response.status_code == 200
    assert response.json()["quantas_xicaras"] == ""


def test_public_cadastro_rejects_false_lgpd(client, cadastro_payload):
    response = client.post("/api/cadastro", json={**cadastro_payload, "lgpd": False})

    assert response.status_code == 400


def test_public_cadastro_rejects_missing_lgpd(client, cadastro_payload):
    payload = cadastro_payload.copy()
    payload.pop("lgpd")

    response = client.post("/api/cadastro", json=payload)

    assert response.status_code == 422
