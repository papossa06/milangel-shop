import os
import secrets
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ADMIN_USER = os.getenv("ADMIN_USER")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")
ALGORITHM = "HS256"
TOKEN_MINUTOS = 60 * 8

if not (SECRET_KEY and ADMIN_USER and ADMIN_PASSWORD_HASH):
    raise RuntimeError("Faltan variables en el archivo .env")
if len(SECRET_KEY) < 32:
    raise RuntimeError("SECRET_KEY es muy corta: usa al menos 32 caracteres")

# --- Límite de intentos fallidos de login por IP (en memoria) ---
MAX_FALLOS = 5
VENTANA_SEGUNDOS = 10 * 60
_fallos = {}  # ip -> deque con la hora de cada fallo
_candado = threading.Lock()  # FastAPI atiende varios logins a la vez en hilos distintos

# Render siempre define RENDER=true en sus servicios
EN_RENDER = os.getenv("RENDER") == "true"


def ip_cliente(request: Request) -> str:
    if EN_RENDER:
        # Todo el tráfico de Render pasa por Cloudflare, que pone aquí la IP real y rechaza
        # las peticiones que ya traen esta cabecera. X-Forwarded-For sí se puede falsificar.
        # Si algún día faltara, todos comparten un mismo contador en vez de quedar sin límite.
        return request.headers.get("cf-connecting-ip", "desconocida")
    return request.client.host if request.client else "desconocida"


def _borrar_vencidos() -> None:
    # Quita los fallos viejos y las IP que ya no tienen ninguno, para no llenar la memoria
    limite = time.monotonic() - VENTANA_SEGUNDOS
    for ip, horas in list(_fallos.items()):
        while horas and horas[0] < limite:
            horas.popleft()
        if not horas:
            del _fallos[ip]


def login_bloqueado(ip: str) -> bool:
    with _candado:
        _borrar_vencidos()
        return len(_fallos.get(ip, ())) >= MAX_FALLOS


def registrar_fallo(ip: str) -> None:
    with _candado:
        _fallos.setdefault(ip, deque()).append(time.monotonic())


def reiniciar_fallos(ip: str) -> None:
    with _candado:
        _fallos.pop(ip, None)


password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def verificar_credenciales(usuario: str, clave: str) -> bool:
    usuario_ok = secrets.compare_digest(usuario.encode(), ADMIN_USER.encode())
    clave_ok = password_hash.verify(clave, ADMIN_PASSWORD_HASH)
    return usuario_ok and clave_ok


def crear_token(usuario: str) -> str:
    vence = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTOS)
    return jwt.encode({"sub": usuario, "exp": vence}, SECRET_KEY, algorithm=ALGORITHM)


def admin_actual(token: str = Depends(oauth2_scheme)) -> str:
    error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token inválido o vencido",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        datos = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise error
    if datos.get("sub") != ADMIN_USER:
        raise error
    return datos["sub"]