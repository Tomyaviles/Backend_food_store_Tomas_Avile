from sqlmodel import select
from app.db.database import create_all_table, session_factory
from app.core.security import hash_password
from app.modules.usuarios.model import Usuario
from app.modules.categorias.model import Categoria
from app.modules.productos.model import Producto
from app.modules.pedidos.model import Pedido, DetallePedido


def run_seed() -> None:
    # Nos aseguramos de que las tablas existan antes de insertar datos
    create_all_table()

    with session_factory() as session:
        # 1. Crear usuario administrador si no existe
        admin = session.exec(select(Usuario).where(Usuario.username == "admin")).first()
        if not admin:
            admin = Usuario(
                username="admin",
                full_name="Administrador Food Store",
                email="admin@foodstore.com",
                hashed_password=hash_password("Admin1234!"),
                role="admin",
                disabled=False,
            )
            session.add(admin)
            print("-> Usuario 'admin' creado.")
        else:
            print("-> Usuario 'admin' ya existe, omitiendo.")

        # 2. Crear categorías base si no existen
        categorias_data = [
            {
                "nombre": "Hamburguesas",
                "descripcion": "Hamburguesas artesanales a la parrilla con pan brioche",
            },
            {
                "nombre": "Pizzas",
                "descripcion": "Pizzas al horno de piedra con masa madre",
            },
            {
                "nombre": "Bebidas",
                "descripcion": "Gaseosas, aguas saborizadas y cervezas artesanales",
            },
        ]

        categorias_map: dict[str, Categoria] = {}
        for cat_info in categorias_data:
            cat = session.exec(
                select(Categoria).where(Categoria.nombre == cat_info["nombre"])
            ).first()
            if not cat:
                cat = Categoria(
                    nombre=cat_info["nombre"],
                    descripcion=cat_info["descripcion"],
                    activo=True,
                )
                session.add(cat)
                session.flush()
                session.refresh(cat)
                print(f"-> Categoría '{cat.nombre}' creada.")
            categorias_map[cat.nombre] = cat

        # 3. Crear 9 productos iniciales (mínimo exigido: 8) si no existen
        productos_data = [
            {
                "categoria": "Hamburguesas",
                "nombre": "Burger Clásica Doble",
                "descripcion": "Doble medallón de carne, cheddar, lechuga, tomate y salsa especial",
                "precio_base": 9500.0,
                "imagen_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=600",
                "stock": 25,
            },
            {
                "categoria": "Hamburguesas",
                "nombre": "Burger Bacon BBQ",
                "descripcion": "Carne 180g, panceta crocante, cebolla caramelizada, cheddar y barbacoa",
                "precio_base": 10800.0,
                "imagen_url": "https://images.unsplash.com/photo-1594212699903-ec8a3eca50f5?w=600",
                "stock": 20,
            },
            {
                "categoria": "Hamburguesas",
                "nombre": "Burger Veggie NotChicken",
                "descripcion": "Medallón vegetal crujiente, palta, rúcula y alioli vegano",
                "precio_base": 9200.0,
                "imagen_url": "https://images.unsplash.com/photo-1520072959219-c595dc870360?w=600",
                "stock": 15,
            },
            {
                "categoria": "Pizzas",
                "nombre": "Pizza Muzzarella Grande",
                "descripcion": "Salsa de tomate casera, abundante muzzarella, aceitunas verdes y orégano",
                "precio_base": 11500.0,
                "imagen_url": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=600",
                "stock": 18,
            },
            {
                "categoria": "Pizzas",
                "nombre": "Pizza Napolitana",
                "descripcion": "Muzzarella, rodajas de tomate fresco, ajo perejil y aceite de oliva",
                "precio_base": 12500.0,
                "imagen_url": "https://images.unsplash.com/photo-1595854341625-f33ee10dbf94?w=600",
                "stock": 15,
            },
            {
                "categoria": "Pizzas",
                "nombre": "Pizza Pepperoni",
                "descripcion": "Muzzarella fundida con rodajas de pepperoni picante",
                "precio_base": 13500.0,
                "imagen_url": "https://images.unsplash.com/photo-1628840042765-356cda07504e?w=600",
                "stock": 12,
            },
            {
                "categoria": "Bebidas",
                "nombre": "Coca-Cola 500ml",
                "descripcion": "Botella individual bien fría",
                "precio_base": 2200.0,
                "imagen_url": "https://images.unsplash.com/photo-1622483767028-3f66f32aef97?w=600",
                "stock": 50,
            },
            {
                "categoria": "Bebidas",
                "nombre": "Limonada con Menta y Jengibre",
                "descripcion": "Vaso de 500ml recién exprimida",
                "precio_base": 3200.0,
                "imagen_url": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=600",
                "stock": 30,
            },
            {
                "categoria": "Bebidas",
                "nombre": "Cerveza Artesanal IPA 473ml",
                "descripcion": "Lata de cerveza artesanal lupulada",
                "precio_base": 4100.0,
                "imagen_url": "https://images.unsplash.com/photo-1535958636474-b021ee887b13?w=600",
                "stock": 24,
            },
        ]

        for prod_info in productos_data:
            existe = session.exec(
                select(Producto).where(Producto.nombre == prod_info["nombre"])
            ).first()
            if not existe:
                categoria = categorias_map[prod_info["categoria"]]
                nuevo_prod = Producto(
                    categoria_id=categoria.id,
                    nombre=prod_info["nombre"],
                    descripcion=prod_info["descripcion"],
                    precio_base=prod_info["precio_base"],
                    imagen_url=prod_info["imagen_url"],
                    stock=prod_info["stock"],
                    disponible=True,
                    activo=True,
                )
                session.add(nuevo_prod)
                print(f"-> Producto '{nuevo_prod.nombre}' creado.")

        session.commit()
        print("Seed finalizado correctamente.")


if __name__ == "__main__":
    run_seed()