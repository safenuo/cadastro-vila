def test_authenticated_admin_can_list_cadastros(client, auth_headers, created_cadastro):
    response = client.get("/api/admin/cadastros", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == created_cadastro["id"]


def test_authenticated_admin_can_read_stats_and_dashboard(client, auth_headers, cadastro_payload):
    payload_1 = cadastro_payload
    payload_2 = {
        **cadastro_payload,
        "nome": "Outra Participante",
        "email": "outra@example.com",
        "cidade": "Uberlandia",
        "toma_cafe_especial": "Nao",
        "quantas_xicaras": "",
    }
    client.post("/api/cadastro", json=payload_1)
    client.post("/api/cadastro", json=payload_2)

    stats_response = client.get("/api/admin/stats", headers=auth_headers)
    dashboard_response = client.get("/api/admin/dashboard", headers=auth_headers)

    assert stats_response.status_code == 200
    assert stats_response.json() == {"total": 2, "impressas": 0, "pendentes": 2}

    assert dashboard_response.status_code == 200
    dashboard = dashboard_response.json()
    assert dashboard["total"] == 2
    assert dashboard["impressas"] == 0
    assert dashboard["pendentes"] == 2
    assert "genero" in dashboard
    assert "cidades" in dashboard
    assert "paises" in dashboard
    assert "cafe_especial" in dashboard
    assert "cadastros_por_dia" in dashboard
    assert "instituicoes" in dashboard


def test_delete_missing_cadastro_returns_404(client, auth_headers):
    response = client.delete("/api/admin/cadastro/999", headers=auth_headers)

    assert response.status_code == 404


def test_authenticated_admin_can_edit_cadastro_and_regenerate_credential(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={
            "nome": "Nome Editado",
            "instituicao": "Instituicao Editada",
            "email": "  EDITADO@EXAMPLE.COM  ",
            "cidade": "Uberlandia",
            "pais": "Brasil",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["nome"] == "Nome Editado"
    assert data["email"] == "editado@example.com"

    credential = client.get(f"/api/admin/credencial/{created_cadastro['id']}", headers=auth_headers)
    assert credential.status_code == 200
    assert credential.content.startswith(b"\x89PNG")


def test_edit_cadastro_rejects_duplicate_email(client, auth_headers, cadastro_payload):
    first = client.post("/api/cadastro", json=cadastro_payload).json()
    second_payload = {**cadastro_payload, "email": "segundo@example.com", "nome": "Segundo"}
    second = client.post("/api/cadastro", json=second_payload).json()

    response = client.patch(
        f"/api/admin/cadastro/{second['id']}",
        headers=auth_headers,
        json={"email": first["email"]},
    )

    assert response.status_code == 409


def test_edit_cadastro_rejects_blank_required_field(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"instituicao": "   "},
    )

    assert response.status_code == 400


def test_edit_cadastro_allows_blank_cpf(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"cpf": ""},
    )

    assert response.status_code == 200
    assert response.json()["cpf"] == ""


def test_edit_cadastro_allows_update_and_clear_sigla(client, auth_headers, created_cadastro):
    update_response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"sigla": " USP "},
    )
    clear_response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"sigla": ""},
    )

    assert update_response.status_code == 200
    assert update_response.json()["sigla"] == "USP"
    assert clear_response.status_code == 200
    assert clear_response.json()["sigla"] == ""


def test_edit_cadastro_rejects_brasil_with_invalid_estado(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"pais": "Brasil", "estado": "Invalido"},
    )

    assert response.status_code == 400


def test_edit_cadastro_rejects_unknown_country(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"pais": "Brazilll"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Selecione um país válido."


def test_edit_cadastro_allows_foreign_country_without_estado(client, auth_headers, created_cadastro):
    response = client.patch(
        f"/api/admin/cadastro/{created_cadastro['id']}",
        headers=auth_headers,
        json={"pais": "Itália", "estado": ""},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["pais"] == "Itália"
    assert data["estado"] == ""


def test_edit_missing_cadastro_returns_404(client, auth_headers):
    response = client.patch("/api/admin/cadastro/999", headers=auth_headers, json={"nome": "Inexistente"})

    assert response.status_code == 404


def test_authenticated_admin_can_delete_cadastro(client, auth_headers, created_cadastro):
    response = client.delete(f"/api/admin/cadastro/{created_cadastro['id']}", headers=auth_headers)

    assert response.status_code == 200

    list_response = client.get("/api/admin/cadastros", headers=auth_headers)
    assert list_response.json() == []
