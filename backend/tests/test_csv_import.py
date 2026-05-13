import io


def csv_file(content: str):
    return {"arquivo": ("cadastros.csv", io.BytesIO(content.encode("utf-8")), "text/csv")}


def test_csv_preview_requires_authentication(client):
    response = client.post("/api/admin/importar-csv/preview", files=csv_file("nome,email,cidade,pais\nA,a@example.com,C,Brasil\n"))

    assert response.status_code in (401, 403)


def test_csv_confirm_requires_authentication(client):
    response = client.post("/api/admin/importar-csv/confirm", json={"rows": []})

    assert response.status_code in (401, 403)


def test_csv_preview_validates_rows_and_duplicates(client, auth_headers, created_cadastro):
    content = "\n".join([
        "nome completo,instituicao,e-mail,cpf,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,UFU,maria@example.com,111,Feminino,Uberlandia,MG,Brasil,Sim",
        "Duplicada Banco,UFU, PARTICIPANTE@EXAMPLE.COM ,222,Outro,Patos de Minas,MG,Brasil,Nao",
        "Duplicada Arquivo,UFU,MARIA@EXAMPLE.COM,333,Feminino,Uberlandia,MG,Brasil,Sim",
        ",UFU,semnome@example.com,444,Outro,Uberlandia,MG,Brasil,Nao",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    data = response.json()
    assert data["total_linhas"] == 4
    assert data["validos"] == 1
    assert data["duplicados"] == 2
    assert data["com_erros"] == 1
    assert [row["status"] for row in data["rows"]] == ["valid", "duplicate_database", "duplicate_file", "error"]


def test_csv_preview_rejects_missing_required_headers(client, auth_headers):
    content = "nome,email\nMaria,maria@example.com\n"

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 400


def test_csv_confirm_imports_selected_valid_rows_and_generates_credentials(client, auth_headers):
    row = {
        "row_number": 2,
        "nome": "Maria Silva",
        "instituicao": "UFU",
        "email": "maria@example.com",
        "cpf": "111",
        "genero": "Feminino",
        "cidade": "Uberlandia",
        "estado": "MG",
        "pais": "Brasil",
        "toma_cafe_especial": "Sim",
        "quantas_xicaras": "2",
        "status": "valid",
        "errors": [],
        "warnings": [],
    }

    response = client.post("/api/admin/importar-csv/confirm", headers=auth_headers, json={"rows": [row]})

    assert response.status_code == 200
    data = response.json()
    assert data["criados"] == 1
    assert data["ignorados"] == 0
    assert data["erros"] == 0

    cadastros = client.get("/api/admin/cadastros", headers=auth_headers).json()
    assert cadastros[0]["email"] == "maria@example.com"
    assert cadastros[0]["cpf"] == "111"
    assert cadastros[0]["estado"] == "Minas Gerais"

    credential = client.get(f"/api/admin/credencial/{cadastros[0]['id']}", headers=auth_headers)
    assert credential.status_code == 200
    assert credential.content.startswith(b"\x89PNG")


def test_csv_import_allows_missing_lgpd_and_empty_quantas_xicaras(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,estado,pais,toma cafe especial,quantas xicaras",
        "Maria Silva,UFU,maria@example.com,111,Feminino,Uberlandia,MG,Brasil,Sim,",
    ])

    preview = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))
    assert preview.status_code == 200
    row = preview.json()["rows"][0]
    assert row["status"] == "valid"
    assert row["aceitou_lgpd"] is False
    assert row["warnings"]

    confirm = client.post("/api/admin/importar-csv/confirm", headers=auth_headers, json={"rows": [row]})
    assert confirm.status_code == 200
    assert confirm.json()["criados"] == 1

    cadastro = client.get("/api/admin/cadastros", headers=auth_headers).json()[0]
    assert cadastro["aceitou_lgpd"] is False
    assert cadastro["lgpd_aceite_em"] is None
    assert cadastro["quantas_xicaras"] == ""


def test_csv_preview_blocks_missing_required_fields_except_quantas_and_lgpd(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,estado,pais,toma cafe especial,quantas xicaras",
        "Maria Silva,,maria@example.com,111,Feminino,Uberlandia,MG,Brasil,Sim,",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    row = response.json()["rows"][0]
    assert row["status"] == "error"
    assert any("Instituicao obrigatorio" in error for error in row["errors"])


def test_csv_preview_requires_valid_estado_for_brasil(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,UFU,maria@example.com,111,Feminino,Uberlandia,,Brasil,Sim",
        "Joao Silva,UFU,joao@example.com,222,Masculino,Uberlandia,Atlantida,Brasil,Sim",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    rows = response.json()["rows"]
    assert [row["status"] for row in rows] == ["error", "error"]
    assert all(any("Estado/UF obrigatorio" in error for error in row["errors"]) for row in rows)


def test_csv_preview_allows_foreign_country_without_estado(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,pais,toma cafe especial",
        "Giulia Rossi,Universita,giulia@example.com,111,Feminino,Roma,Itália,Nao",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    row = response.json()["rows"][0]
    assert row["status"] == "valid"
    assert row["estado"] == ""


def test_csv_preview_allows_missing_cpf_header(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,UFU,maria@example.com,Feminino,Uberlandia,MG,Brasil,Sim",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    row = response.json()["rows"][0]
    assert row["status"] == "valid"
    assert row["cpf"] == ""


def test_csv_preview_and_confirm_preserve_optional_sigla(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,sigla,email,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,Universidade Federal de Uberlandia,UFU,maria@example.com,Feminino,Uberlandia,MG,Brasil,Sim",
    ])

    preview = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert preview.status_code == 200
    row = preview.json()["rows"][0]
    assert row["status"] == "valid"
    assert row["sigla"] == "UFU"

    confirm = client.post("/api/admin/importar-csv/confirm", headers=auth_headers, json={"rows": [row]})

    assert confirm.status_code == 200
    assert confirm.json()["criados"] == 1
    cadastro = client.get("/api/admin/cadastros", headers=auth_headers).json()[0]
    assert cadastro["sigla"] == "UFU"


def test_csv_preview_normalizes_country_aliases(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,UFU,maria@example.com,111,Feminino,Uberlandia,MG,BR,Sim",
        "Giulia Rossi,Universita,giulia@example.com,222,Feminino,Roma,,Italia,Nao",
        "John Smith,Company,john@example.com,333,Masculino,New York,,USA,Sim",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    rows = response.json()["rows"]
    assert [row["status"] for row in rows] == ["valid", "valid", "valid"]
    assert [row["pais"] for row in rows] == ["Brasil", "Itália", "Estados Unidos"]


def test_csv_preview_rejects_unknown_country(client, auth_headers):
    content = "\n".join([
        "nome,instituicao,email,cpf,genero,cidade,estado,pais,toma cafe especial",
        "Maria Silva,UFU,maria@example.com,111,Feminino,Uberlandia,MG,Brazilll,Sim",
    ])

    response = client.post("/api/admin/importar-csv/preview", headers=auth_headers, files=csv_file(content))

    assert response.status_code == 200
    row = response.json()["rows"][0]
    assert row["status"] == "error"
    assert any("País não reconhecido" in error for error in row["errors"])


def test_csv_confirm_ignores_database_duplicates(client, auth_headers, created_cadastro):
    row = {
        "row_number": 2,
        "nome": "Participante Teste",
        "instituicao": "Instituicao Teste",
        "email": "participante@example.com",
        "cpf": "000.000.000-00",
        "genero": "Outro",
        "cidade": "Patos de Minas",
        "estado": "MG",
        "pais": "Brasil",
        "toma_cafe_especial": "Sim",
        "quantas_xicaras": "",
        "status": "valid",
        "errors": [],
        "warnings": [],
    }

    response = client.post("/api/admin/importar-csv/confirm", headers=auth_headers, json={"rows": [row]})

    assert response.status_code == 200
    assert response.json()["criados"] == 0
    assert response.json()["ignorados"] == 1
