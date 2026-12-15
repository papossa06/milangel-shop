from main import SessionLocal, Producto

ZAPATOS = [
    {"nombre": "Retro Cemento Blanco", "marca": "Jordan", "categoria": "mujer",  "foto_url": "1.jpg"},
    {"nombre": "Retro Black & Naranja", "marca": "Jordan", "categoria": "hombre", "foto_url": "2.jpg"},
    {"nombre": "P-6000 Azul Menta",     "marca": "Nike",   "categoria": "hombre", "foto_url": "3.jpg"},
    {"nombre": "Shox Ride Rosa",        "marca": "Nike",   "categoria": "mujer",  "foto_url": "4.jpg"},
    {"nombre": "Retro Denim Dorado",    "marca": "Jordan", "categoria": "mujer",  "foto_url": "5.jpg"},
    {"nombre": "Retro Flight Gris",     "marca": "Jordan", "categoria": "hombre", "foto_url": "6.jpg"},
    {"nombre": "Low Nocta Beige",       "marca": "Jordan", "categoria": "hombre", "foto_url": "7.jpg"},
    {"nombre": "Retro Cemento + Gorra", "marca": "Jordan", "categoria": "hombre", "foto_url": "8.jpg"},
    {"nombre": "Cali Court Blanco",     "marca": "Puma",   "categoria": "mujer",  "foto_url": "9.jpg"},
]

db = SessionLocal()

if db.query(Producto).count() > 0:
    print("Ya hay productos, no se agregó nada.")
else:
    for datos in ZAPATOS:
        db.add(Producto(**datos))
    db.commit()
    print(f"Se agregaron {len(ZAPATOS)} zapatos.")

db.close()