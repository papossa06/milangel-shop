from fastapi import FastAPI, Depends
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from fastapi.middleware.cors import CORSMiddleware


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
    allow_methods=["GET"],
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

