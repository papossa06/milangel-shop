import base64
import os

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
    secure=True,
)

TIPOS_PERMITIDOS = {"image/jpeg", "image/png", "image/webp"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB


def subir_foto(archivo) -> str:
    if archivo.content_type not in TIPOS_PERMITIDOS:
        raise HTTPException(status_code=415, detail="Solo se permiten fotos JPG, PNG o WEBP")

    # Se lee un byte de más para saber si se pasó del límite sin cargar archivos gigantes
    contenido = archivo.file.read(MAX_BYTES + 1)
    if len(contenido) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="La foto pesa más de 5 MB")

    datos = base64.b64encode(contenido).decode()
    try:
        resultado = cloudinary.uploader.upload(
            f"data:{archivo.content_type};base64,{datos}",
            folder="milangel",
            transformation=[{"width": 1200, "crop": "limit", "quality": "auto"}],
        )
    except Exception:
        raise HTTPException(status_code=502, detail="No se pudo subir la foto, intenta de nuevo")

    return resultado["secure_url"]