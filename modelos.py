import json
from datetime import datetime
from functools import singledispatchmethod

# Categorías disponibles: tupla de tuplas (id, nombre). Son inmutables.
CATEGORIAS = (
    ("PER", "Periféricos"),
    ("ENE", "Cargadores y energía"),
    ("PRO", "Fundas y protección"),
    ("LAP", "Laptops"),
    ("CEL", "Celulares y tablets"),
    ("OTR", "Otros"),
)

CATEGORIA_POR_DEFECTO = CATEGORIAS[-1]  # ("OTR", "Otros")


def obtener_categoria(id_categoria):
    """Devuelve la tupla (id, nombre) de la categoría, o la de por defecto."""
    for categoria in CATEGORIAS:
        if categoria[0] == id_categoria:
            return categoria
    return CATEGORIA_POR_DEFECTO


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
    """Maneja los productos en un diccionario {codigo: producto} y las ventas."""

    def __init__(self):
        self.productos = {}
        self.ventas = []

    def agregar(self, producto):
        self.productos[producto.codigo] = producto

    def existe_codigo(self, codigo):
        return codigo in self.productos

    def obtener(self, codigo):
        """Devuelve el producto con ese código, o None si no existe."""
        return self.productos.get(codigo)

    def listar(self):
        return list(self.productos.values())

    def registrar_venta(self, codigo, cantidad):
        """Descuenta stock y guarda la venta (la usan los CSV y los tests)."""
        producto = self.obtener(codigo)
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

    def agrupar_por_categoria(self):
        """Devuelve un diccionario {nombre_categoria: [productos]}."""
        grupos = {}
        for p in self.productos.values():
            grupos.setdefault(p.categoria[1], []).append(p)
        return grupos

    # Sobrecarga de métodos: el mismo método "buscar" se comporta distinto
    # según el tipo del parámetro (str o tuple).
    @singledispatchmethod
    def buscar(self, criterio):
        raise TypeError("Criterio de búsqueda no soportado")

    @buscar.register
    def _(self, criterio: str):
        """Sobrecarga 1: busca por código o parte del nombre."""
        texto = criterio.lower()
        return [
            p for p in self.productos.values()
            if texto == p.codigo.lower() or texto in p.nombre.lower()
        ]

    @buscar.register
    def _(self, criterio: tuple):
        """Sobrecarga 2: busca por categoría (tupla id, nombre)."""
        return [p for p in self.productos.values() if p.categoria == criterio]

    # ---------- Persistencia (datos.json) ----------

    def guardar(self, ruta="datos.json"):
        datos = {
            "productos": [self._producto_a_dict(p) for p in self.productos.values()],
            "ventas": [dict(v.__dict__) for v in self.ventas],
        }
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
        except OSError as error:
            print(f"\nError al guardar datos: {error}")
            return False
        return True

    def cargar(self, ruta="datos.json"):
        """Carga productos y ventas desde el JSON. Devuelve False si no se pudo."""
        clases = {
            "Accesorio": Accesorio,
            "Equipo": Equipo,
            "Equipo reacondicionado": EquipoReacondicionado,
        }
        try:
            with open(ruta, encoding="utf-8") as archivo:
                datos = json.load(archivo)
            productos = {}
            for d in datos.get("productos", []):
                d = dict(d)
                clase = clases.get(d.pop("tipo"), Producto)
                d["categoria"] = obtener_categoria(d.pop("categoria_id", None))
                producto = clase(**d)
                productos[producto.codigo] = producto

            ventas = []
            for d in datos.get("ventas", []):
                venta = Venta.__new__(Venta)  # evita recalcular fecha y total
                venta.__dict__.update(d)
                ventas.append(venta)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"\nNo se pudo leer '{ruta}': {error}")
            return False

        self.productos = productos
        self.ventas = ventas
        return True

    @staticmethod
    def _producto_a_dict(p):
        d = {
            "tipo": p.tipo(),
            "codigo": p.codigo,
            "nombre": p.nombre,
            "precio": p.precio,
            "stock": p.stock,
            "categoria_id": p.categoria[0],
        }
        for campo in ("compatible_con", "meses_garantia", "meses_uso"):
            if hasattr(p, campo):
                d[campo] = getattr(p, campo)
        return d
