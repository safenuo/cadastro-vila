import pytest


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/api/admin/cadastros"),
        ("get", "/api/admin/stats"),
        ("get", "/api/admin/dashboard"),
        ("get", "/api/admin/credencial/1"),
        ("get", "/api/admin/credencial/1/pdf"),
        ("patch", "/api/admin/cadastro/1"),
        ("post", "/api/admin/credencial/1/imprimir"),
        ("post", "/api/admin/credencial/1/desmarcar"),
        ("delete", "/api/admin/cadastro/1"),
    ],
)
def test_admin_routes_require_authentication(client, method, path):
    response = getattr(client, method)(path)

    assert response.status_code in (401, 403)


def test_admin_route_rejects_invalid_token(client):
    response = client.get(
        "/api/admin/cadastros",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code in (401, 403)
