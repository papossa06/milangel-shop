import pytest

ZAPATO = {"nombre": "Zapato", "categoria": "mujer", "precio": 100, "foto_url": "1.jpg"}


def crear(cliente, admin, **cambios):
    respuesta = cliente.post("/productos", json={**ZAPATO, **cambios}, headers=admin)
    assert respuesta.status_code == 201
    return respuesta.json()["id"]


@pytest.mark.parametrize(
    "metodo, ruta",
    [
        ("GET", "/admin/prueba"),
        ("GET", "/admin/productos"),
        ("POST", "/productos"),
        ("PUT", "/productos/1"),
        ("DELETE", "/productos/1"),
        ("POST", "/admin/subir-foto"),
    ],
)
def test_rutas_de_admin_sin_token(cliente, metodo, ruta):
    assert cliente.request(metodo, ruta).status_code == 401


def test_producto_oculto_no_sale_en_el_catalogo(cliente, admin):
    visible = crear(cliente, admin)
    crear(cliente, admin, activo=False)
    assert [p["id"] for p in cliente.get("/productos").json()] == [visible]


def test_precio_negativo(cliente, admin):
    respuesta = cliente.post("/productos", json={**ZAPATO, "precio": -1}, headers=admin)
    assert respuesta.status_code == 422


def test_foto_de_otro_dominio(cliente, admin):
    datos = {**ZAPATO, "foto_url": "https://otro-sitio.com/foto.jpg"}
    assert cliente.post("/productos", json=datos, headers=admin).status_code == 422


def test_catalogo_ordenado_por_id_despues_de_editar(cliente, admin):
    ids = [crear(cliente, admin) for _ in range(3)]
    assert [p["id"] for p in cliente.get("/productos").json()] == ids

    editado = {**ZAPATO, "nombre": "Editado"}
    assert cliente.put(f"/productos/{ids[0]}", json=editado, headers=admin).status_code == 200
    assert [p["id"] for p in cliente.get("/productos").json()] == ids
