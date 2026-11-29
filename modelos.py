from datetime import datetime


class Producto:
    """Clase base para todos los productos de la tienda."""

    def __init__(self, codigo, nombre, precio, stock, categoria=CATEGORIA_POR_DEFECTO):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.categoria = categoria  # tupla (id, nombre)

    def descripcion(self):
        return (
            f"[{self.codigo}] {self.nombre} - S/ {self.precio:.2f} | "
            f"Stock: {self.stock} | Categoría: {self.categoria[1]}"
        )

    def tipo(self):
        return "General"


class Reacondicionado:
    """Clase auxiliar: aporta los meses de uso previo del equipo."""

    def __init__(self, meses_uso=0, **kwargs):
        super().__init__(**kwargs)
        self.meses_uso = meses_uso


# Herencia simple
class Accesorio(Producto):
    def __init__(self, compatible_con="Universal", **kwargs):
        super().__init__(**kwargs)
        self.compatible_con = compatible_con

    def descripcion(self):  # polimorfismo (sobrescritura)
        return super().descripcion() + f" | Compatible con: {self.compatible_con}"

    def tipo(self):
        return "Accesorio"


# Herencia simple
class Equipo(Producto):
    def __init__(self, meses_garantia=0, **kwargs):
        super().__init__(**kwargs)
        self.meses_garantia = meses_garantia

    def descripcion(self):  # polimorfismo (sobrescritura)
        return super().descripcion() + f" | Garantía: {self.meses_garantia} meses"

    def tipo(self):
        return "Equipo"


# Herencia múltiple donde hereda de Reacondicionado y de Equipo
class EquipoReacondicionado(Reacondicionado, Equipo):
    def descripcion(self):  # polimorfismo (sobrescritura)
        return super().descripcion() + f" | Uso previo: {self.meses_uso} meses"

    def tipo(self):
        return "Equipo reacondicionado"


class Venta:
    """Conserva los datos del producto al momento de realizar la venta."""

    def __init__(self, producto, cantidad):
        self.fecha = datetime.now().isoformat(timespec="seconds")
        self.codigo_producto = producto.codigo
        self.nombre_producto = producto.nombre
        self.tipo_producto = producto.tipo()
        self.precio_unitario = producto.precio
        self.cantidad = cantidad
        self.total = producto.precio * cantidad


class Inventario:
    """Maneja la lista de productos y las ventas registradas."""

    def __init__(self):
        self.productos = []
        self.ventas = []

    def agregar(self, producto):
        self.productos[producto.codigo] = producto

    def existe_codigo(self, codigo):
        return codigo in self.productos

    def obtener(self, codigo):
        """Devuelve el producto con ese código, o None si no existe."""
        return self.productos.get(codigo)

    def listar(self):
        return self.productos

    def registrar_venta(self, codigo, cantidad):
        producto = next((p for p in self.productos if p.codigo == codigo), None)
        if producto is None:
            raise ValueError("No existe un producto con ese código.")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")
        if cantidad > producto.stock:
            raise ValueError("No hay stock suficiente para esa cantidad.")

        venta = Venta(producto, cantidad)
        producto.stock -= cantidad
        self.ventas.append(venta)
        return venta
