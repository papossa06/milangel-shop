import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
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