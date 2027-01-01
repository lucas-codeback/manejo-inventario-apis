# Inventory API (FastAPI + MySQL)

API REST para la gestión de inventario, catálogo de productos, control de movimientos de stock (entradas y salidas) y autenticación mediante tokens JWT.

## Tecnologías utilizadas
* **Python** & **FastAPI**
* **MySQL** & **SQLAlchemy** (`pymysql`)
* **Pydantic** (validación de datos y esquemas)
* **JWT** (`pyjwt`) & **Argon2** (`pwdlib`) para autenticación y hashing de contraseñas
* **python-dotenv** para gestión de variables de entorno

## Estructura del proyecto
```text
inventario_api/
├── routers/
│   ├── auth.py          # Registro y login de usuarios
│   ├── categories.py    # CRUD de categorías
│   ├── products.py      # CRUD de productos
│   └── movements.py     # Registro de movimientos y cálculo de stock
├── database.py          # Configuración de conexión a MySQL con SQLAlchemy
├── main.py              # Punto de entrada de la aplicación FastAPI
├── schemas.py           # Modelos de validación con Pydantic
├── security.py          # Hashing de contraseñas (Argon2) y manejo de JWT
├── schema.sql           # Script SQL para crear la base de datos y tablas
├── .env.example         # Plantilla de variables de entorno
├── .gitignore           # Exclusión de .env, .venv y archivos temporales
└── requirements.txt     # Dependencias exactas del proyecto
```

## Características principales
* **CRUD completo** de categorías (`/categories`) y productos (`/products`) con validaciones y control de integridad referencial (`404`, `409`, `422`).
* **Movimientos de stock (`/movements`)**: registro histórico de entradas (`IN`) y salidas (`OUT`).
* **Cálculo de stock en tiempo real (`/products/{product_id}/stock`)**: consulta SQL con `LEFT JOIN`, `COALESCE` y `SUM(CASE WHEN ...)` que calcula el stock actual y alerta si está por debajo del stock mínimo (`low_stock`).
* **Autenticación y autorización (`/register`, `/login`)**: contraseñas encriptadas con Argon2 y protección de rutas de escritura mediante Bearer Token (JWT).
* **Seguridad**: consultas SQL parametrizadas (`:param`) para prevenir inyecciones SQL y credenciales aisladas en `.env`.

## Endpoints principales

### Autenticación (`auth`)
* `POST /register` — Registra un nuevo usuario (contraseña hasheada con Argon2).
* `POST /login` — Inicia sesión y devuelve un token JWT (`access_token`).

### Categorías (`categories`)
* `GET /categories` — Lista todas las categorías.
* `POST /categories` — Crea una nueva categoría *(requiere token JWT)*.
* `PUT /categories/{category_id}` — Actualiza una categoría existente *(requiere token JWT)*.
* `DELETE /categories/{category_id}` — Elimina una categoría sin productos asociados *(requiere token JWT)*.

### Productos (`products`)
* `GET /products` — Lista todos los productos.
* `POST /products` — Crea un nuevo producto *(requiere token JWT)*.
* `PUT /products/{product_id}` — Actualiza un producto existente *(requiere token JWT)*.
* `DELETE /products/{product_id}` — Elimina un producto sin movimientos asociados *(requiere token JWT)*.

### Movimientos y Stock (`movements`)
* `GET /movements` — Lista el historial de movimientos de inventario.
* `POST /movements` — Registra una entrada (`IN`) o salida (`OUT`) de stock *(requiere token JWT)*.
* `GET /products/{product_id}/stock` — Calcula el stock actual de un producto y verifica si está bajo el `min_stock`.

## Instalación y uso local

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/TU_USUARIO/inventario_api.git
   cd inventario_api
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python -m venv .venv
   # En Windows:
   .venv\Scripts\activate
   # En Linux/Mac:
   source .venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno:**
   Crea un archivo `.env` en la raíz basado en `.env.example` con tus credenciales de MySQL y tu `SECRET_KEY`.

5. **Crear la base de datos:**
   Ejecuta el script `schema.sql` en MySQL Workbench para crear `inventory_db` y sus tablas (`categories`, `products`, `movements`, `users`).

6. **Iniciar el servidor:**
   ```bash
   uvicorn main:app --reload
   ```

7. **Documentación interactiva:**
   Abre `http://127.0.0.1:8000/docs` en tu navegador para explorar y probar los endpoints con Swagger UI.