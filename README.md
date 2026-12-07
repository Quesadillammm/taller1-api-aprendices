# API de Aprendices — Taller 1

API REST para gestionar **aprendices (trainees)** del SENA. Está construida con **FastAPI**, validación con **Pydantic v2** y persistencia en **MongoDB**. Incluye un modo en memoria para ejecutar y probar el proyecto sin base de datos.

> Esta es una implementación propia. No es una copia del repositorio de otro compañero.

## Demo en producción

- API: <https://taller1-api-aprendices.onrender.com>
- Documentación Swagger: <https://taller1-api-aprendices.onrender.com/docs>
- Documentación ReDoc: <https://taller1-api-aprendices.onrender.com/redoc>
- Estado del servicio: <https://taller1-api-aprendices.onrender.com/health>

> El servicio está desplegado desde el repositorio <https://github.com/Quesadillammm/taller1-api-aprendices>, en la cuenta de Render del autor.

## Características

- CRUD completo de aprendices: crear, listar, consultar, actualizar y eliminar.
- Validación de datos con Pydantic v2 (`EmailStr`, longitudes, estado y teléfono).
- Búsqueda por nombre, apellido, correo, programa o ficha.
- Filtro por estado (`activo` / `inactivo`).
- Documentación automática con Swagger UI y ReDoc.
- Repositorio en memoria para desarrollo/pruebas y repositorio MongoDB para producción.
- Pruebas funcionales con Pytest y `TestClient`.
- Configuración lista para desplegar en Render.

## Tecnologías

| Componente | Tecnología |
| --- | --- |
| Lenguaje | Python 3.11+ |
| Framework | FastAPI |
| Servidor | Uvicorn |
| Validación | Pydantic v2 |
| Base de datos | MongoDB (PyMongo) |
| Pruebas | Pytest + HTTPX |
| Despliegue | Render |

## Estructura

```text
taller1_api_propio/
├── app/
│   ├── config.py          # Variables de entorno
│   ├── dependencies.py    # Selección del repositorio
│   ├── main.py            # Aplicación FastAPI
│   ├── repository.py      # Repositorio en memoria y MongoDB
│   ├── schemas.py         # Esquemas Pydantic
│   └── routers/
│       └── trainees.py    # Endpoints del CRUD
├── tests/
│   ├── conftest.py
│   └── test_trainees.py
├── .env.example
├── .gitignore
├── pyproject.toml
├── render.yaml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Endpoints

La API expone las rutas con el prefijo `/api/v1`.

| Método | Ruta | Descripción |
| --- | --- | --- |
| `GET` | `/` | Información general de la API |
| `GET` | `/health` | Estado del servicio |
| `GET` | `/api/v1/trainees` | Lista aprendices (admite `?q=` y `?estado=`) |
| `GET` | `/api/v1/trainees/{id}` | Consulta un aprendiz |
| `POST` | `/api/v1/trainees` | Crea un aprendiz |
| `PUT` | `/api/v1/trainees/{id}` | Reemplaza todos los datos de un aprendiz |
| `PATCH` | `/api/v1/trainees/{id}` | Actualiza parcialmente un aprendiz |
| `DELETE` | `/api/v1/trainees/{id}` | Elimina un aprendiz |

### Ejemplo de creación

```bash
curl -X POST http://localhost:8000/api/v1/trainees \
  -H "Content-Type: application/json" \
  -d '{
    "nombres": "Ana María",
    "apellidos": "Gómez Pérez",
    "email": "ana.gomez@example.com",
    "telefono": "+57 300 123 4567",
    "programa": "ADSO",
    "ficha": "3494620",
    "estado": "activo"
  }'
```

## Ejecución local

```bash
# 1. Crear y activar el entorno virtual
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar la API
uvicorn app.main:app --reload
```

Abre:

- Documentación Swagger: <http://localhost:8000/docs>
- Documentación ReDoc: <http://localhost:8000/redoc>
- Estado del servicio: <http://localhost:8000/health>

Sin `MONGODB_URI`, la API usa un repositorio en memoria. Los datos se pierden al reiniciar el servidor.

## Conectar MongoDB Atlas

1. Crea una cuenta gratuita en <https://www.mongodb.com/atlas>.
2. Crea un clúster gratuito (M0).
3. Crea un usuario de base de datos con contraseña.
4. En **Network Access**, permite tu IP o `0.0.0.0/0` para pruebas.
5. Copia la cadena de conexión y crea un archivo `.env` a partir de `.env.example`:

```env
MONGODB_URI=mongodb+srv://usuario:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB=taller1_api
CORS_ORIGINS=*
```

La aplicación crea automáticamente la colección `trainees` y un índice único en `email`.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

Las pruebas usan un repositorio en memoria, por lo que no necesitan MongoDB ni conexión a internet.

## Despliegue en Render

1. Sube este proyecto a un repositorio **de tu propia cuenta de GitHub**.
2. En Render, crea un **New Web Service** y conecta ese repositorio.
3. Configura:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Agrega las variables de entorno:
   - `MONGODB_URI`: tu cadena de conexión de MongoDB Atlas.
   - `MONGODB_DB`: `taller1_api`.
   - `CORS_ORIGINS`: `*` o el dominio de tu frontend.
5. Despliega y verifica:
   - `https://TU-SERVICIO.onrender.com/`
   - `https://TU-SERVICIO.onrender.com/docs`
   - `https://TU-SERVICIO.onrender.com/health`

También puedes usar el archivo `render.yaml` como Blueprint.

## Cómo comprobar que el despliegue es tuyo

- La URL del repositorio debe tener **tu usuario** de GitHub, no el de otra persona.
- Los commits deben estar firmados con **tu nombre y tu correo**.
- El servicio de Render debe estar conectado a **tu repositorio**.
- En el README y en la entrega, usa **tu enlace de Render**, no el de un compañero.

## Autor

**Andrés Camilo Córdoba Ramírez** — SENA ADSO.

> Si tu nombre es diferente, cámbialo en esta sección y en la configuración de Git antes de hacer el commit.
