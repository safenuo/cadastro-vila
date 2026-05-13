import credential


def test_credential_uses_uppercase_sigla_when_present(monkeypatch):
    drawn_lines = []

    def fake_draw_text_line(draw, text, *args, **kwargs):
        drawn_lines.append(text)

    monkeypatch.setattr(credential, "_draw_text_line", fake_draw_text_line)

    credential.gerar_credencial(
        nome="Laurence Rodrigues do Amaral",
        instituicao="Universidade Federal de Uberlandia",
        sigla=" ufu ",
        cidade="Uberlandia",
        pais="Brasil",
    )

    assert drawn_lines[0] == "UFU"


def test_credential_uses_instituicao_when_sigla_is_empty(monkeypatch):
    institution_blocks = []

    def fake_draw_institution_block(draw, text, *args, **kwargs):
        institution_blocks.append(text)
        return 0

    monkeypatch.setattr(credential, "_draw_institution_block", fake_draw_institution_block)

    credential.gerar_credencial(
        nome="Laurence Rodrigues do Amaral",
        instituicao="Universidade Federal de Uberlandia",
        sigla="",
        cidade="Uberlandia",
        pais="Brasil",
    )

    assert institution_blocks[0] == "Universidade Federal de Uberlandia"


def test_institution_without_sigla_wraps_to_multiple_lines():
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (credential.LABEL_WIDTH_PX, credential.LABEL_HEIGHT_PX))
    draw = ImageDraw.Draw(img)
    lines, _, _, _ = credential._institution_layout(
        draw,
        "Instituto Federal do Triangulo Mineiro Campus Patos de Minas",
        credential._mm(18),
        credential._mm(27.4),
    )

    assert len(lines) == 2


def test_name_fallback_uses_first_and_last_before_ellipsis(monkeypatch):
    full_name = "Isabella Maria Fernandes Albuquerque de Carvalho"

    def fake_text_size(draw, text, font):
        if text == full_name:
            return (999, 10)
        return (80, 10)

    monkeypatch.setattr(credential, "_text_size", fake_text_size)

    fitted_text, _ = credential._fit_name_line(None, full_name, 100)

    assert fitted_text == "Isabella Carvalho"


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
    assert img.size == (732, 343)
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
    assert b"/MediaBox [ 0 0 175.748 82.20472" in response.content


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
