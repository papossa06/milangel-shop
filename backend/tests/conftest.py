import os
import sys
import tempfile
from pathlib import Path

import pytest
from pwdlib import PasswordHash

# main.py se conecta a la base al importarse, así que todo esto va ANTES de importarlo
CARPETA = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
USUARIO = "admin-prueba"
CLAVE = "clave-de-prueba"

os.environ["PYTHON_DOTENV_DISABLED"] = "true"  # load_dotenv() no lee el .env real
os.environ["DATABASE_URL"] = f"sqlite:///{Path(CARPETA.name).as_posix()}/pruebas.db"
os.environ["SECRET_KEY"] = "clave-falsa-solo-para-pruebas-1234567890"
os.environ["ADMIN_USER"] = USUARIO
os.environ["ADMIN_PASSWORD_HASH"] = PasswordHash.recommended().hash(CLAVE)
os.environ["CLOUDINARY_CLOUD_NAME"] = "falso"
os.environ["CLOUDINARY_API_KEY"] = "falso"
os.environ["CLOUDINARY_API_SECRET"] = "falso"
os.environ["ALLOWED_ORIGINS"] = ""
os.environ["DOCS_ENABLED"] = "false"
os.environ.pop("CLOUDINARY_URL", None)
os.environ.pop("RENDER", None)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from sqlalchemy import event, make_url

import auth
import main

# Freno de seguridad: si la base no es la temporal, no corre ninguna prueba
if main.engine.url != make_url(os.environ["DATABASE_URL"]):
    pytest.exit("Las pruebas no están usando la base temporal", returncode=1)


# SQLite casi siempre devuelve por id aunque falte el order_by. Con esto invierte el
# orden de las consultas que no lo tienen, y así la prueba del catálogo sí detecta el error.
@event.listens_for(main.engine, "connect")
def invertir_sin_order_by(conexion, _):
    conexion.execute("PRAGMA reverse_unordered_selects = ON")


main.engine.dispose()  # cierra la conexión que se abrió al importar main


@pytest.fixture(autouse=True)
def empezar_de_cero():
    # Cada prueba arranca con la base vacía y sin fallos de login
    main.Base.metadata.drop_all(main.engine)
    main.Base.metadata.create_all(main.engine)
    auth._fallos.clear()


@pytest.fixture
def cliente_desde():
    # Crea un cliente que se conecta desde la IP indicada
    def crear(ip):
        return TestClient(main.app, client=(ip, 50000))

    return crear


@pytest.fixture
def cliente(cliente_desde):
    return cliente_desde("10.0.0.1")


@pytest.fixture
def admin():
    # Cabecera con un token válido, sin pasar por /login
    return {"Authorization": f"Bearer {auth.crear_token(USUARIO)}"}


@pytest.fixture
def entrar():
    # Intenta iniciar sesión y devuelve el código de respuesta
    def intentar(cliente, clave=CLAVE, headers=None):
        datos = {"username": USUARIO, "password": clave}
        return cliente.post("/login", data=datos, headers=headers).status_code

    return intentar
