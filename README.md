# Food Store — Backend API

API REST para la gestión de **Food Store** (catálogo de categorías y productos, autenticación de usuarios y flujo de pedidos), desarrollada con **FastAPI**, **SQLModel** y **PostgreSQL**.

## Arquitectura

El proyecto sigue una arquitectura en capas por módulo (`app/modules/<modulo>/`):
- **Router**: definición de endpoints y validación de entrada/salida.
- **Service**: lógica de negocio.
- **Repository / UoW**: acceso a datos y manejo de transacciones.
- **Model / Schema**: modelos de base de datos (`SQLModel`) y DTOs de Pydantic.

Entidades principales: `Usuario`, `Categoria`, `Producto`, `Pedido` y `DetallePedido`.

## Requisitos

- Python 3.12+
- PostgreSQL en ejecución

## Instalación y configuración

1. **Clonar el repositorio y entrar al directorio del backend:**
   ```bash
   cd backend_foodstore

2. **Crear y activar el entorno virutal**

python3 -m venv venv
source venv/bin/activate

3. **Instalar despendencias**
pip install -r requirements.txt

4. **Configura las variables de entorno(.env)**

DATABASE_URL=postgresql://usuario:password@localhost:5432/foodstore
SECRET_KEY=tu_clave_secreta_segura
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_ORIGIN=http://localhost:5173


## Inicialización de datos (Seed)
**Para crear los datos iniciales (como el usuario administrador, categorías y productos de prueba), ejecuta:**
python -m app.db.seed


## Endpoints principales

* POST /api/v1/auth/token — Inicia sesión y guarda la cookie HttpOnly.

* GET /api/v1/auth/me — Devuelve los datos del usuario autenticado.

* /api/v1/categorias — Gestión y listado de categorías.

* /api/v1/productos — Gestión y listado de productos.

* /api/v1/pedidos — Creación, consulta y cambio de estado de pedidos (requiere autenticación; cambios de estado administrativos requieren rol admin).

