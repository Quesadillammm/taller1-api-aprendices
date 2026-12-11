"""Pruebas funcionales del CRUD de aprendices."""


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["estado"] == "ok"
    assert body["almacenamiento"] in {"memoria", "mongodb"}


def test_crear_y_consultar(client, trainee_payload):
    response = client.post("/api/v1/trainees", json=trainee_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"]
    assert data["email"] == "ana.gomez@example.com"
    assert data["fecha_registro"]

    list_response = client.get("/api/v1/trainees")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    get_response = client.get(f"/api/v1/trainees/{data['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["nombres"] == "Ana María"


def test_correo_duplicado(client, trainee_payload):
    assert client.post("/api/v1/trainees", json=trainee_payload).status_code == 201
    response = client.post("/api/v1/trainees", json=trainee_payload)
    assert response.status_code == 409


def test_validacion_correo_y_telefono(client, trainee_payload):
    invalid = {**trainee_payload, "email": "no-es-correo", "telefono": "abc"}
    response = client.post("/api/v1/trainees", json=invalid)
    assert response.status_code == 422


def test_actualizar_parcial_y_eliminar(client, trainee_payload):
    created = client.post("/api/v1/trainees", json=trainee_payload).json()

    response = client.patch(f"/api/v1/trainees/{created['id']}", json={"estado": "inactivo"})
    assert response.status_code == 200
    assert response.json()["estado"] == "inactivo"

    delete_response = client.delete(f"/api/v1/trainees/{created['id']}")
    assert delete_response.status_code == 204
    assert client.get(f"/api/v1/trainees/{created['id']}").status_code == 404


def test_busqueda_y_filtro(client, trainee_payload):
    client.post("/api/v1/trainees", json=trainee_payload)
    client.post(
        "/api/v1/trainees",
        json={
            **trainee_payload,
            "nombres": "Carlos",
            "email": "carlos@example.com",
            "estado": "inactivo",
        },
    )

    response = client.get("/api/v1/trainees", params={"q": "ana"})
    assert response.status_code == 200
    assert len(response.json()) == 1

    response = client.get("/api/v1/trainees", params={"estado": "inactivo"})
    assert response.status_code == 200
    assert response.json()[0]["nombres"] == "Carlos"
