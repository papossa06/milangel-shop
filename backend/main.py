from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from auth import verificar_credenciales, crear_token, admin_actual


engine = create_engine(
    "sqlite:///./milangel.db",
    connect_args={"check_same_thread": False},
)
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

Base.metadata.create_all(bind=engine)

app = FastAPI(title="milAngel API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # solo para desarrollo luego se limita al netlify
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close

@app.get("/productos")
def listar_productos(db: Session = Depends(get_db)):
    return db.query(Producto).filter(Producto.activo == True).all() #endpoint publico

@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if not verificar_credenciales(form.username, form.password):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
    return {"access_token": crear_token(form.username), "token_type": "bearer"}


@app.get("/admin/prueba")
def prueba(admin: str = Depends(admin_actual)):
    return {"mensaje": f"Hola {admin}, tienes acceso"}