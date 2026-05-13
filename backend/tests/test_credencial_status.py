def test_authenticated_admin_can_get_credential_png(client, auth_headers, created_cadastro):
    response = client.get(
        f"/api/admin/credencial/{created_cadastro['id']}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"
    assert response.content.startswith(b"\x89PNG")
    from PIL import Image
    import io

    img = Image.open(io.BytesIO(response.content))
    assert img.mode == "RGBA"
    assert img.size == (1181, 732)
    assert img.getpixel((0, 0))[3] == 0


def test_get_missing_credential_returns_404(client, auth_headers):
    response = client.get("/api/admin/credencial/999", headers=auth_headers)

    assert response.status_code == 404


def test_authenticated_admin_can_get_credential_pdf(client, auth_headers, created_cadastro):
    response = client.get(
        f"/api/admin/credencial/{created_cadastro['id']}/pdf",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "application/pdf" in response.headers["content-type"]
    assert response.content.startswith(b"%PDF")
    assert b"/MediaBox [ 0 0 283.4646 175.748" in response.content


def test_get_missing_credential_pdf_returns_404(client, auth_headers):
    response = client.get("/api/admin/credencial/999/pdf", headers=auth_headers)

    assert response.status_code == 404


def test_authenticated_admin_can_mark_credential_as_printed(client, auth_headers, created_cadastro):
    response = client.post(
        f"/api/admin/credencial/{created_cadastro['id']}/imprimir",
        headers=auth_headers,
    )

    assert response.status_code == 200

    list_response = client.get("/api/admin/cadastros", headers=auth_headers)
    cadastro = list_response.json()[0]
    assert cadastro["credencial_impressa"] is True


def test_mark_missing_credential_as_printed_returns_404(client, auth_headers):
    response = client.post("/api/admin/credencial/999/imprimir", headers=auth_headers)

    assert response.status_code == 404


def test_authenticated_admin_can_unmark_printed_credential(client, auth_headers, created_cadastro):
    cadastro_id = created_cadastro["id"]
    mark_response = client.post(
        f"/api/admin/credencial/{cadastro_id}/imprimir",
        headers=auth_headers,
    )
    unmark_response = client.post(
        f"/api/admin/credencial/{cadastro_id}/desmarcar",
        headers=auth_headers,
    )

    assert mark_response.status_code == 200
    assert unmark_response.status_code == 200
    assert unmark_response.json()["credencial_impressa"] is False


def test_unmark_missing_credential_returns_404(client, auth_headers):
    response = client.post("/api/admin/credencial/999/desmarcar", headers=auth_headers)

    assert response.status_code == 404
