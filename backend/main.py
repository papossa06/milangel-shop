from fastapi import FastAPI, Depends, Request
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from auth import verificar_credenciales, crear_token, admin_actual
from auth import ip_cliente, login_bloqueado, registrar_fallo, reiniciar_fallos
from typing import Optional, Literal
from pydantic import BaseModel, Field
from fastapi import UploadFile, File
from fotos import subir_foto
import os
from dotenv import load_dotenv


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./milangel.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)


SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Producto(Base):
    __tablename__ = "productos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    marca = Column(String)
    categoria = Column(String, nullable=False)  #hombre o mujer
    precio = Column(Float)
    foto_url = Column(String)
    activo = Column(Boolean, default=True)

class ProductoIn(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    marca: Optional[str] = Field(default=None, max_length=100)
    categoria: Literal["hombre", "mujer"]
    precio: Optional[float] = Field(default=None, ge=0)
    # Solo se aceptan fotos de Cloudinary o un nombre de archivo del propio sitio (1.jpg)
    foto_url: Optional[str] = Field(
        default=None,
        max_length=500,
        pattern=r"^(https://res\.cloudinary\.com/\S+|[A-Za-z0-9_\-]+\.(jpg|jpeg|png|webp))$",
    )
    activo: bool = True

Base.metadata.create_all(bind=engine)

# DOCS_ENABLED=false en producción oculta /docs y /openapi.json
DOCS_ACTIVAS = os.getenv("DOCS_ENABLED", "true").lower() == "true"
app = FastAPI(
    title="milAngel API",
    docs_url="/docs" if DOCS_ACTIVAS else None,
    redoc_url=None,
    openapi_url="/openapi.json" if DOCS_ACTIVAS else None,
)

# Sin ALLOWED_ORIGINS no se permite ningún sitio externo (en local usa ALLOWED_ORIGINS=*)
ORIGENES = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGENES,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Para el monitoreo que mantiene despierta la API. No consulta la base de datos,
# así Neon puede seguir dormida. HEAD es el método que usan muchos monitores.
@app.api_route("/salud", methods=["GET", "HEAD"], include_in_schema=False)
def salud():
    return {"estado": "ok"}

@app.get("/productos")
def listar_productos(db: Session = Depends(get_db)):
    # Sin order_by, Postgres puede cambiar el orden al editar un producto
    return db.query(Producto).filter(Producto.activo == True).order_by(Producto.id).all() #endpoint publico

@app.post("/login")
def login(request: Request, form: OAuth2PasswordRequestForm = Depends()):
    ip = ip_cliente(request)
    if login_bloqueado(ip):
        raise HTTPException(status_code=429, detail="Demasiados intentos. Espera unos minutos e inténtalo de nuevo.")
    if not verificar_credenciales(form.username, form.password):
        registrar_fallo(ip)
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    reiniciar_fallos(ip)
    return {"access_token": crear_token(form.username), "token_type": "bearer"}


@app.get("/admin/prueba")
def prueba(admin: str = Depends(admin_actual)):
    return {"mensaje": f"Hola {admin}, tienes acceso"}

@app.get("/admin/productos")
def listar_todos(db: Session = Depends(get_db), admin: str = Depends(admin_actual)):
    # Incluye los ocultos
    return db.query(Producto).order_by(Producto.id).all()


@app.post("/productos", status_code=201)
def crear_producto(
    datos: ProductoIn,
    db: Session = Depends(get_db),
    admin: str = Depends(admin_actual),
):
    producto = Producto(**datos.model_dump())
    db.add(producto)
    db.commit()
    db.refresh(producto)  #trae el id que se asigna en la db
    return producto


@app.put("/productos/{producto_id}")
def editar_producto(
    producto_id: int,
    datos: ProductoIn,
    db: Session = Depends(get_db),
    admin: str = Depends(admin_actual),
):
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    for campo, valor in datos.model_dump().items():
        setattr(producto, campo, valor)
    db.commit()
    db.refresh(producto)
    return producto


@app.delete("/productos/{producto_id}", status_code=204)
def borrar_producto(
    producto_id: int,
    db: Session = Depends(get_db),
    admin: str = Depends(admin_actual),
):
    producto = db.get(Producto, producto_id)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    db.delete(producto)
    db.commit()

@app.post("/admin/subir-foto")
def ruta_subir_foto(foto: UploadFile = File(...), admin: str = Depends(admin_actual)):
    return {"foto_url": subir_foto(foto)}