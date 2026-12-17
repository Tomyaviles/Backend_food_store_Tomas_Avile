from datetime import datetime, timezone
from app.modules.usuarios.model import Usuario
from app.modules.pedidos.model import Pedido, DetallePedido
from app.modules.pedidos.schemas import (
    PedidoCreate,
    PedidoRead,
    PedidosPaginados,
    ResumenPedidos,
)
from app.modules.pedidos.unit_of_work import PedidoUnitOfWork
from app.modules.productos.service import ProductoNoEncontrado


# --- Excepciones de dominio del módulo Pedidos ---
class PedidoNoEncontrado(Exception):
    pass


class PedidoAjeno(Exception):
    pass


class ProductoRepetido(Exception):
    pass


class ProductoNoDisponible(Exception):
    pass


class StockInsuficiente(Exception):
    pass


class TransicionInvalida(Exception):
    pass


# --- Máquina de estados (RN-02) ---
# Diccionario que define a qué estados puede pasar cada estado actual.
# ENTREGADO y CANCELADO tienen conjuntos vacíos porque son estados terminales.
TRANSICIONES_VALIDAS: dict[str, set[str]] = {
    "PENDIENTE": {"EN_PREPARACION", "CANCELADO"},
    "EN_PREPARACION": {"ENTREGADO", "CANCELADO"},
    "ENTREGADO": set(),
    "CANCELADO": set(),
}


class PedidoService:
    def __init__(self, uow: PedidoUnitOfWork):
        self.uow = uow

    def crear_pedido(self, data: PedidoCreate, usuario: Usuario) -> PedidoRead:
        # Abrimos la transacción atómica (RN-01)
        with self.uow as uow:
            # 1. Validamos que no haya productos repetidos en los ítems del carrito
            ids_vistos: set[int] = set()
            for item in data.items:
                if item.producto_id in ids_vistos:
                    raise ProductoRepetido(
                        f"El producto con ID {item.producto_id} está repetido en el pedido"
                    )
                ids_vistos.add(item.producto_id)

            # 2. Creamos la cabecera del Pedido en estado PENDIENTE
            nuevo_pedido = Pedido(
                usuario_id=usuario.id,
                estado="PENDIENTE",
                forma_pago=data.forma_pago,
                direccion_entrega=data.direccion_entrega,
                notas=data.notas,
                total=0.0,
            )
            uow.pedidos.add(nuevo_pedido)  # Genera el ID del pedido sin hacer commit aún

            total_acumulado = 0.0

            # 3. Iteramos cada ítem: validamos, descontamos stock y creamos la línea inmutable
            for item in data.items:
                # Buscamos producto activo (si no existe o activo=False -> 404)
                producto = uow.productos.get_active_by_id(item.producto_id)
                if not producto:
                    raise ProductoNoEncontrado(
                        f"El producto con ID {item.producto_id} no existe o está inactivo"
                    )

                # Verificamos disponibilidad comercial
                if not producto.disponible:
                    raise ProductoNoDisponible(
                        f"El producto '{producto.nombre}' no está disponible actualmente"
                    )

                # Verificamos stock suficiente
                if producto.stock < item.cantidad:
                    raise StockInsuficiente(
                        f"Stock insuficiente para '{producto.nombre}'. "
                        f"Disponible: {producto.stock}, solicitado: {item.cantidad}"
                    )

                # Descontamos el stock del producto
                producto.stock -= item.cantidad
                uow.session.add(producto)

                # Calculamos subtotal y creamos DetallePedido copiando nombre y precio (RN-05)
                subtotal = round(producto.precio_base * item.cantidad, 2)
                detalle = DetallePedido(
                    pedido_id=nuevo_pedido.id,
                    producto_id=producto.id,
                    cantidad=item.cantidad,
                    nombre_producto=producto.nombre,
                    precio_unitario=producto.precio_base,
                    subtotal=subtotal,
                )
                uow.session.add(detalle)
                total_acumulado += subtotal

            # 4. Asignamos el total final al pedido
            nuevo_pedido.total = round(total_acumulado, 2)
            uow.session.add(nuevo_pedido)
            uow.session.flush()
            uow.session.refresh(nuevo_pedido)

            # 5. Convertimos a PedidoRead dentro del bloque (carga pedido.items)
            # Al salir del 'with' sin errores, UnitOfWork ejecutará commit()
            return PedidoRead.model_validate(nuevo_pedido)

    def listar_pedidos(
        self,
        usuario: Usuario,
        skip: int = 0,
        limit: int = 20,
        estado: str | None = None,
    ) -> PedidosPaginados:
        with self.uow as uow:
            # RN-04: Si es admin ve todos (usuario_id=None); si es user solo ve los suyos
            filtro_usuario = None if usuario.role == "admin" else usuario.id
            total, pedidos = uow.pedidos.list_paginado(
                skip=skip,
                limit=limit,
                usuario_id=filtro_usuario,
                estado=estado,
            )
            items_read = [PedidoRead.model_validate(p) for p in pedidos]
            return PedidosPaginados(total=total, items=items_read)

    def obtener_por_id(self, pedido_id: int, usuario: Usuario) -> PedidoRead:
        with self.uow as uow:
            pedido = uow.pedidos.get_by_id(pedido_id)
            if not pedido:
                raise PedidoNoEncontrado("Pedido no encontrado")

            # RN-04: Si no es admin y el pedido pertenece a otro usuario -> 403
            if usuario.role != "admin" and pedido.usuario_id != usuario.id:
                raise PedidoAjeno("No tienes permiso para ver este pedido")

            return PedidoRead.model_validate(pedido)

    def _restituir_stock_de_pedido(self, uow: PedidoUnitOfWork, pedido: Pedido) -> None:
        """Método interno auxiliar que devuelve el stock de cada línea al cancelar (RN-03)."""
        for item in pedido.items:
            producto = uow.productos.get_by_id(item.producto_id)
            if producto:
                producto.stock += item.cantidad
                uow.session.add(producto)

    def cambiar_estado_admin(self, pedido_id: int, nuevo_estado: str) -> PedidoRead:
        with self.uow as uow:
            pedido = uow.pedidos.get_by_id(pedido_id)
            if not pedido:
                raise PedidoNoEncontrado("Pedido no encontrado")

            # RN-02: Validamos contra el diccionario de transiciones permitidas
            permitidos = TRANSICIONES_VALIDAS.get(pedido.estado, set())
            if nuevo_estado not in permitidos:
                raise TransicionInvalida(
                    f"No se puede pasar un pedido de '{pedido.estado}' a '{nuevo_estado}'"
                )

            # RN-03: Si el admin pasa el pedido a CANCELADO, restituimos el stock
            if nuevo_estado == "CANCELADO":
                self._restituir_stock_de_pedido(uow, pedido)

            pedido.estado = nuevo_estado
            pedido.updated_at = datetime.now(timezone.utc)
            uow.session.add(pedido)
            uow.session.flush()
            uow.session.refresh(pedido)
            return PedidoRead.model_validate(pedido)

    def cancelar_por_dueno(self, pedido_id: int, usuario: Usuario) -> PedidoRead:
        with self.uow as uow:
            pedido = uow.pedidos.get_by_id(pedido_id)
            if not pedido:
                raise PedidoNoEncontrado("Pedido no encontrado")

            # RN-04: Solo el dueño puede cancelar desde este endpoint
            if pedido.usuario_id != usuario.id:
                raise PedidoAjeno("No tienes permiso para cancelar un pedido ajeno")

            # RN-04: El cliente solo puede cancelar si el pedido sigue en PENDIENTE
            if pedido.estado != "PENDIENTE":
                raise TransicionInvalida(
                    f"Solo puedes cancelar pedidos en estado PENDIENTE (estado actual: {pedido.estado})"
                )

            # RN-03: Restituimos el stock en la misma transacción
            self._restituir_stock_de_pedido(uow, pedido)

            pedido.estado = "CANCELADO"
            pedido.updated_at = datetime.now(timezone.utc)
            uow.session.add(pedido)
            uow.session.flush()
            uow.session.refresh(pedido)
            return PedidoRead.model_validate(pedido)

    def obtener_resumen(self) -> ResumenPedidos:
        with self.uow as uow:
            conteos = uow.pedidos.count_by_estado()
            pedidos_hoy = uow.pedidos.count_pedidos_hoy()
            ingresos = uow.pedidos.sum_ingresos_entregados()

            return ResumenPedidos(
                pendientes=conteos["PENDIENTE"],
                en_preparacion=conteos["EN_PREPARACION"],
                entregados=conteos["ENTREGADO"],
                cancelados=conteos["CANCELADO"],
                pedidos_hoy=pedidos_hoy,
                ingresos_entregados=round(ingresos, 2),
            )