# milAngel shop 👟

Catálogo web de una tienda de zapatos, con carrito que envía el pedido por WhatsApp y panel de administración para que la dueña suba, edite, oculte y elimine productos desde el celular, sin tocar código.

- **Sitio:** https://milange-shop.netlify.app
- **API:** https://milangel-shop.onrender.com
- **Panel de administración:** `/admin.html` (requiere usuario y contraseña)

## Capturas

| Catálogo | Carrito en el celular |
|---|---|
| <img src="docs/catalogo.jpg" alt="Catálogo de zapatos con filtros y botón Agregar" width="560"> | <img src="docs/carrito.jpg" alt="Carrito con tres zapatos y botón para confirmar el pedido por WhatsApp" width="220"> |

## Arquitectura

```
Celular / PC ──► Netlify (HTML + CSS + JS)
                    │  fetch
                    ▼
               Render (FastAPI) ──► Neon (PostgreSQL)  → productos
                    │
                    └────────────► Cloudinary           → fotos nuevas
```

| Pieza | Servicio | Plan |
|---|---|---|
| Frontend estático | Netlify | Gratis |
| API (FastAPI) | Render | Gratis (se duerme tras 15 min sin uso; la primera visita tarda ~1 min) |
| Base de datos | Neon (Postgres) | Gratis (1 GB) |
| Fotos | Cloudinary | Gratis |

## Estructura

```
.
├── index.html        # catálogo público
├── Script.js         # carga productos de la API, filtros hombre/mujer y carrito
├── admin.html        # panel: login, crear, editar, ocultar, eliminar
├── 1.jpg … 9.jpg     # fotos originales
├── docs/             # capturas del README
├── netlify.toml      # bloquea /backend y añade cabeceras de seguridad
└── backend/
    ├── main.py       # app FastAPI, modelos y rutas
    ├── auth.py       # login, JWT, límite de intentos
    ├── fotos.py      # subida de fotos a Cloudinary
    ├── seed.py       # carga los 9 zapatos iniciales
    ├── hash_password.py  # genera el hash de la contraseña
    ├── .env.example  # plantilla de variables, sin valores reales
    ├── tests/        # pruebas con pytest
    ├── requirements.txt
    └── requirements-dev.txt  # lo anterior + herramientas de pruebas
```

## API

| Método | Ruta | Acceso | Qué hace |
|---|---|---|---|
| GET | `/salud` | Público | Responde "ok" sin usar la base de datos (para el monitoreo) |
| GET | `/productos` | Público | Productos activos |
| POST | `/login` | Público | Devuelve un token (8 h). Máx. 5 fallos por IP cada 10 min, luego 429 |
| GET | `/admin/prueba` | Admin | Comprueba que el token sirve |
| GET | `/admin/productos` | Admin | Todos los productos, incluidos los ocultos |
| POST | `/productos` | Admin | Crea un producto |
| PUT | `/productos/{id}` | Admin | Edita un producto |
| DELETE | `/productos/{id}` | Admin | Elimina un producto |
| POST | `/admin/subir-foto` | Admin | Sube una foto (JPG/PNG/WEBP, máx. 5 MB) y devuelve su URL |

## Variables de entorno

Van en `backend/.env` (local) o en *Environment* de Render (producción). **Nunca se suben a Git.** `backend/.env.example` es la plantilla: cópiala como `.env` y pon tus valores.

| Variable | Descripción |
|---|---|
| `SECRET_KEY` | Clave para firmar tokens. Mínimo 32 caracteres, distinta en local y producción |
| `ADMIN_USER` | Usuario del administrador |
| `ADMIN_PASSWORD_HASH` | Hash Argon2 de la contraseña (se genera con `hash_password.py`) |
| `DATABASE_URL` | Conexión a Postgres (Neon). Si falta, usa SQLite local |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Credenciales de Cloudinary |
| `ALLOWED_ORIGINS` | Sitios autorizados por CORS, separados por coma. Si falta, no se autoriza ninguno (en local usa `*`) |
| `DOCS_ENABLED` | `false` oculta `/docs` y `/openapi.json`. Por defecto `true` |

## Correr en local

```bash
git clone https://github.com/papossa06/milangel-shop
cd milangel-shop/backend
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
python hash_password.py        # genera ADMIN_PASSWORD_HASH (pégalo en .env)
copy .env.example .env         # Linux/Mac: cp .env.example .env  (luego pon tus valores)
python seed.py                 # solo la primera vez
uvicorn main:app --reload
```

Abre `index.html` con Live Server. En local el front usa `http://127.0.0.1:8000`; en producción, la URL de Render.

## Pruebas

Desde `backend/`, con el entorno virtual activado:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Usan una base SQLite temporal y credenciales falsas: no leen `.env` ni tocan Neon o Cloudinary.

## Despliegue

- **Render:** Root Directory `backend` · Build `pip install -r requirements.txt` · Start `uvicorn main:app --host 0.0.0.0 --port $PORT`. Las variables de entorno se pegan sin comillas.
- **Netlify:** despliega la raíz del repo; `main` es producción y cada rama genera un *branch deploy* (agrégalo a `ALLOWED_ORIGINS` si quieres probar desde ahí).

## Seguridad

- Contraseña con Argon2 y comparación en tiempo constante; sesión con JWT (HS256, 8 h).
- Todas las rutas de escritura exigen token; sin token responden 401.
- Límite de 5 intentos fallidos de login por IP cada 10 minutos; un login correcto reinicia el contador. En Render la IP sale de `CF-Connecting-IP` (la pone Cloudflare), no de `X-Forwarded-For`, que el cliente puede falsificar.
- Validación de entradas: tamaños máximos, precio ≥ 0, categoría `hombre`/`mujer`, y `foto_url` solo de Cloudinary o archivo local.
- Fotos: solo JPG/PNG/WEBP, máx. 5 MB, redimensionadas a 1200 px.
- CORS cerrado por defecto; `/backend` bloqueado en Netlify; cabeceras `nosniff`, `X-Frame-Options` y `Referrer-Policy`.
- Los secretos nunca están en el repo (historial revisado) y `.env` está en `.gitignore`.
- Texto de los productos escapado en el front para evitar XSS.

Límites conocidos: el token vive en `localStorage`, no se puede revocar uno solo (cambiar `SECRET_KEY` cierra todas las sesiones) y el límite de intentos se guarda en memoria, así que se reinicia si Render reinicia el servicio. Al ser por IP, quienes comparten una misma red comparten el contador, y no frena un ataque repartido entre muchas IP (por eso la contraseña debe ser larga y única).
