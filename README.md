# milAngel shop

Catálogo web de zapatos deportivos y urbanos para una tienda real. Los clientes ven los productos, filtran por categoría (hombre / mujer) y piden por WhatsApp con un mensaje ya armado.

El proyecto empezó como una página estática y está creciendo hacia un **backend propio con API REST y un panel de administración**, para que la dueña pueda subir, editar y ocultar zapatos sin tocar código.

**Sitio publicado:** https://milange-shop.netlify.app

> Estado: en desarrollo. El sitio publicado todavía es la versión estática; el backend vive en la rama `api-front` y aún no está desplegado.

## Características

- Catálogo con filtro Todos / Hombre / Mujer
- Botón "Consultar" que abre WhatsApp con el nombre del zapato (mensaje codificado con `encodeURIComponent`)
- Diseño responsive con menú móvil
- Los productos se cargan desde la API con `fetch` (rama `api-front`)
- Precio opcional: si no hay precio se muestra "Consultar precio"
- API en FastAPI con login de administrador (JWT) y contraseña con hash (Argon2)

## Tecnologías

| Parte | Tecnología |
|---|---|
| Front | HTML, CSS y JavaScript sin frameworks |
| Backend | Python, FastAPI, SQLAlchemy |
| Base de datos | SQLite (después PostgreSQL) |
| Seguridad | JWT (PyJWT), Argon2 (pwdlib), variables de entorno con python-dotenv |
| Despliegue | Netlify (front); backend por definir (Render o Railway) |

## Estructura

```
milangel-shop/
├── index.html
├── Style.css
├── Script.js
├── backend/
│   ├── main.py            # API y modelo de datos
│   ├── auth.py            # login, token JWT y protección de rutas
│   ├── seed.py            # carga los zapatos iniciales
│   ├── hash_password.py   # genera el hash de la contraseña del admin
│   └── requirements.txt
└── README.md
```

## Cómo correrlo en local

Requisitos: Python 3.13 y Git.

```powershell
git clone https://github.com/TU_USUARIO/TU_REPO.git
cd TU_REPO
git checkout api-front
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**Crear el archivo `backend/.env`** (no se sube a Git):

```powershell
python hash_password.py
python -c "import secrets; print(secrets.token_hex(32))"
```

```
SECRET_KEY=la_llave_generada
ADMIN_USER=nombre_del_admin
ADMIN_PASSWORD_HASH='el_hash_generado'
```

**Cargar los datos y arrancar el servidor:**

```powershell
python seed.py
python -m uvicorn main:app --reload
```

- API: http://127.0.0.1:8000/productos
- Documentación interactiva: http://127.0.0.1:8000/docs
- Front: abre `index.html` en el navegador (o con Live Server)

## API

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| GET | `/productos` | Público | Lista los zapatos activos |
| POST | `/login` | Público | Devuelve un token JWT para el admin |
| GET | `/admin/prueba` | Admin | Comprueba que el token funciona |
| POST | `/productos` | Admin | Crear zapato (pendiente) |
| PUT | `/productos/{id}` | Admin | Editar zapato (pendiente) |
| DELETE | `/productos/{id}` | Admin | Borrar zapato (pendiente) |

## Hoja de ruta

- [x] Sitio estático publicado en Netlify
- [x] Modelo de datos y `GET /productos`
- [x] Front conectado a la API
- [x] Login de administrador con JWT
- [x] Crear, editar, ocultar y borrar zapatos
- [x] Subida de fotos a un servicio externo
- [x] Panel de administración (`admin.html`) usable desde el celular
- [ ] Despliegue del backend y limitar CORS al dominio del sitio
- [ ] Carrito con botón "Confirmar pedido por WhatsApp"

## Autor

Juan José Ossa Builes, estudiante de Ingeniería de Sistemas en la Universidad de Medellín.
