import csv
import textwrap

import ui
from modelos import CATEGORIAS, Accesorio, Equipo, EquipoReacondicionado


def mostrar_tabla_productos(productos, limite=5):
    """Tabla estándar de productos (la usan servicios.py y ventas.py)."""
    filas = [
        [
            f"{ui.ACENTO}{p.codigo}{ui.RESET}",
            p.nombre,
            ui.etiqueta_tipo(p.tipo()),
            f"S/ {p.precio:.2f}",
            ui.nivel_stock(p.stock, limite),
        ]
        for p in productos
    ]
    ui.tabla(
        ["CÓDIGO", "NOMBRE", "TIPO", "PRECIO", "STOCK"],
        filas,
        ["<", "<", "<", ">", "<"],
    )


# ---------- Entrada de datos con validación ----------


def leer_texto(mensaje):
    """Pide un texto que no esté vacío."""
    while True:
        valor = ui.pedir(mensaje)
        if valor:
            return valor
        ui.mensaje_error("No puede estar vacío.")


def leer_decimal(mensaje):
    """Pide un número decimal no negativo."""
    while True:
        try:
            valor = float(ui.pedir(mensaje))
            if valor < 0:
                ui.mensaje_error("No puede ser negativo.")
                continue
            return valor
        except ValueError:
            ui.mensaje_error("Escribe un número válido.")


def leer_entero(mensaje):
    """Pide un número entero no negativo."""
    while True:
        try:
            valor = int(ui.pedir(mensaje))
            if valor < 0:
                ui.mensaje_error("No puede ser negativo.")
                continue
            return valor
        except ValueError:
            ui.mensaje_error("Escribe un número entero válido.")


def pedir_codigo_nuevo(inventario, ejemplo="A01"):
    """Pide un código que todavía no exista en el inventario."""
    while True:
        codigo = leer_texto(f"Código (ej: {ejemplo}): ").upper()
        if inventario.existe_codigo(codigo):
            ui.mensaje_error("Ese código ya existe, prueba con otro.")
        else:
            return codigo


def pedir_categoria():
    """Muestra las categorías (tupla) y devuelve la tupla elegida."""
    ui.seccion("Categoría")
    ui.opciones(
        [(str(numero), nombre) for numero, (_, nombre) in enumerate(CATEGORIAS, start=1)]
    )

    while True:
        opcion = ui.pedir(f"Elige la categoría (1-{len(CATEGORIAS)}): ")
        if opcion.isdigit() and 1 <= int(opcion) <= len(CATEGORIAS):
            return CATEGORIAS[int(opcion) - 1]
        ui.mensaje_error("Opción inválida.")


# ---------- Opciones del menú ----------


def registrar_producto(inventario):
    ui.seccion("Registrar producto")
    ui.opciones([
        ("1", "Accesorio (mouse, cargador, funda)"),
        ("2", "Equipo (laptop, celular, tablet)"),
        ("3", "Equipo reacondicionado"),
    ])

    while True:
        tipo = ui.pedir("Elige el tipo (1-3): ")
        if tipo in ("1", "2", "3"):
            break
        ui.mensaje_error("Opción inválida.")

    ejemplos = {"1": "A01", "2": "E01", "3": "R01"}
    print()
    codigo = pedir_codigo_nuevo(inventario, ejemplos[tipo])
    nombre = leer_texto("Nombre: ")
    precio = leer_decimal("Precio (S/): ")
    stock = leer_entero("Stock inicial: ")
    categoria = pedir_categoria()

    datos = {
        "codigo": codigo,
        "nombre": nombre,
        "precio": precio,
        "stock": stock,
        "categoria": categoria,
    }

    print()
    if tipo == "1":
        datos["compatible_con"] = leer_texto("Compatible con (ej: PC, Android, Universal): ")
        producto = Accesorio(**datos)
    elif tipo == "2":
        datos["meses_garantia"] = leer_entero("Meses de garantía: ")
        producto = Equipo(**datos)
    else:
        datos["meses_garantia"] = leer_entero("Meses de garantía: ")
        datos["meses_uso"] = leer_entero("Meses de uso previo: ")
        producto = EquipoReacondicionado(**datos)

    inventario.agregar(producto)

    ui.seccion("Producto registrado")
    mostrar_tabla_productos([producto])
    print()
    ui.mensaje_ok(f"Producto '{nombre}' registrado correctamente.")


def listar_productos(inventario):
    grupos = inventario.agrupar_por_categoria()  # {categoria: [productos]}

    if not grupos:
        ui.seccion("Lista de productos")
        ui.mensaje_aviso("No hay productos registrados todavía.")
        return

    for categoria, productos in grupos.items():
        ui.seccion(f"{categoria} ({len(productos)})")
        mostrar_tabla_productos(productos)

    todos = inventario.listar()
    unidades = sum(p.stock for p in todos)
    valor = sum(p.precio * p.stock for p in todos)

    ui.seccion("Resumen del inventario")
    ui.tarjetas([
        ("PRODUCTOS", len(todos), ui.PRIMARIO),
        ("CATEGORÍAS", len(grupos), ui.ACENTO),
        ("UNIDADES", unidades, ui.PRIMARIO),
        ("VALOR INVENTARIO", f"S/ {valor:,.2f}", ui.OK),
    ])
    print()
    ui.mensaje_ok("Lista generada correctamente en la consola.")


def buscar_producto(inventario):
    ui.seccion("Buscar producto")
    productos = inventario.listar()

    if not productos:
        ui.mensaje_aviso("No hay productos registrados todavía.")
        return

    mostrar_tabla_productos(productos)

    texto = leer_texto("\nEscribe el código o parte del nombre: ")

    # Usa la sobrecarga de Inventario.buscar (versión para str)
    encontrados = inventario.buscar(texto)

    if not encontrados:
        ui.mensaje_error("No se encontró ningún producto con ese dato.")
        return

    ui.seccion(f"Resultados ({len(encontrados)})")
    for p in encontrados:
        # polimorfismo: cada clase arma su propia descripción
        lineas = textwrap.wrap(p.descripcion(), ui.ANCHO - 4)
        ui.caja(lineas, f"{p.codigo} - detalle")


def reponer_stock(inventario):
    ui.seccion("Reponer stock")
    productos = inventario.listar()

    if not productos:
        ui.mensaje_aviso("No hay productos registrados todavía.")
        return

    mostrar_tabla_productos(productos)

    codigo = leer_texto("\nCódigo del producto a reponer: ").upper()
    coincidencias = list(filter(lambda p: p.codigo == codigo, productos))

    if not coincidencias:
        ui.mensaje_error("Código no encontrado.")
        return

    producto = coincidencias[0]
    ui.mensaje_info(f"{producto.nombre} | Stock actual: {producto.stock}")

    while True:
        cantidad = leer_entero("Cantidad a agregar: ")
        if cantidad > 0:
            break
        ui.mensaje_error("La cantidad debe ser mayor a 0.")

    producto.stock += cantidad
    print()
    ui.mensaje_ok(
        f"Stock repuesto correctamente. "
        f"'{producto.nombre}' ahora tiene {producto.stock} unidad(es)."
    )


# ---------- Opción 7: Detectar stock bajo (closure) ----------


def crear_filtro_stock_bajo(limite):
    """Closure: recuerda el límite mínimo de stock para evaluar cada producto."""
    def tiene_stock_bajo(producto):
        return producto.stock < limite

    return tiene_stock_bajo


def detectar_stock_bajo(inventario):
    ui.seccion("Detectar stock bajo")
    productos = inventario.listar()

    if not productos:
        ui.mensaje_aviso("No hay productos registrados todavía.")
        return

    limite = leer_entero("Mostrar productos con stock menor a (ej: 5): ")
    es_stock_bajo = crear_filtro_stock_bajo(limite)
    bajos = list(filter(es_stock_bajo, productos))

    ui.seccion(f"Stock bajo (menos de {limite} unidades)")
    if not bajos:
        ui.mensaje_ok("Todos los productos tienen stock suficiente.")
        return

    mostrar_tabla_productos(bajos, limite)
    print()
    ui.mensaje_aviso(f"Total con stock bajo: {len(bajos)} producto(s)")                                          


# ---------- Opción 6: Ordenar productos (con lambda) ----------

# clave del menú -> (nombre visible, lambda que extrae el valor por el que se ordena)
CRITERIOS_ORDEN = {
    "1": ("Nombre", lambda p: p.nombre.lower()),
    "2": ("Precio", lambda p: p.precio),
    "3": ("Stock", lambda p: p.stock),
    "4": ("Código", lambda p: p.codigo),
}


def pedir_criterio_orden():
    """Muestra los criterios y devuelve la tupla (nombre, lambda) elegida."""
    ui.seccion("Ordenar por")
    ui.opciones([(clave, nombre) for clave, (nombre, _) in CRITERIOS_ORDEN.items()])

    while True:
        opcion = ui.pedir(f"Elige el criterio (1-{len(CRITERIOS_ORDEN)}): ")
        if opcion in CRITERIOS_ORDEN:
            return CRITERIOS_ORDEN[opcion]
        ui.mensaje_error("Opción inválida.")


def pedir_sentido_orden():
    """Devuelve True si el orden debe ser descendente."""
    ui.seccion("Sentido del orden")
    ui.opciones([
        ("1", "Ascendente (de menor a mayor)"),
        ("2", "Descendente (de mayor a menor)"),
    ])

    while True:
        opcion = ui.pedir("Elige el sentido (1-2): ")
        if opcion in ("1", "2"):
            return opcion == "2"
        ui.mensaje_error("Opción inválida.")


def ordenar_productos(inventario):
    ui.seccion("Ordenar productos")
    productos = inventario.listar()

    if not productos:
        ui.mensaje_aviso("No hay productos registrados todavía.")
        return

    nombre_criterio, clave_orden = pedir_criterio_orden()
    descendente = pedir_sentido_orden()

    # sorted() crea una lista nueva: el inventario original no se modifica
    ordenados = sorted(productos, key=clave_orden, reverse=descendente)

    sentido = "descendente" if descendente else "ascendente"
    ui.seccion(f"Productos por {nombre_criterio.lower()} ({sentido})")
    mostrar_tabla_productos(ordenados)
    print()
    ui.mensaje_ok(f"{len(ordenados)} producto(s) ordenados por {nombre_criterio.lower()}.")


# ---------- Opciones 9 y 10: Exportar a CSV ----------


def exportar_productos_csv(inventario, ruta="productos.csv"):
    campos = [
        "codigo", "nombre", "tipo", "precio", "stock",
        "compatible_con", "meses_garantia", "meses_uso",
    ]
    productos = inventario.listar()

    # Vista en consola
    ui.seccion("Reporte de productos")
    mostrar_tabla_productos(productos)

    try:
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()
            for producto in productos:
                escritor.writerow({
                    "codigo": producto.codigo,
                    "nombre": producto.nombre,
                    "tipo": producto.tipo(),
                    "precio": producto.precio,
                    "stock": producto.stock,
                    "compatible_con": getattr(producto, "compatible_con", ""),
                    "meses_garantia": getattr(producto, "meses_garantia", ""),
                    "meses_uso": getattr(producto, "meses_uso", ""),
                })
    except OSError as error:
        print()
        ui.mensaje_error(f"Error al exportar productos: {error}")
        return False

    print()
    ui.mensaje_ok(f"Productos exportados a '{ruta}' ({len(productos)} registro(s)).")
    return True


def exportar_ventas_csv(inventario, ruta="ventas.csv"):
    campos = [
        "fecha", "codigo_producto", "nombre_producto", "tipo_producto",
        "precio_unitario", "cantidad", "total",
    ]
    ventas = inventario.ventas

    # Vista en consola, con fila de TOTAL
    ui.seccion("Reporte de ventas")
    filas = [
        [
            v.fecha.replace("T", " "),
            f"{ui.ACENTO}{v.codigo_producto}{ui.RESET}",
            v.nombre_producto,
            ui.etiqueta_tipo(v.tipo_producto),
            f"S/ {v.precio_unitario:.2f}",
            v.cantidad,
            f"S/ {v.total:.2f}",
        ]
        for v in ventas
    ]
    if ventas:
        filas.append([
            "", "", "", "", "",
            f"{ui.BOLD}TOTAL{ui.RESET}",
            f"{ui.BOLD}{ui.OK}S/ {sum(v.total for v in ventas):.2f}{ui.RESET}",
        ])
    ui.tabla(
        ["FECHA", "CÓDIGO", "PRODUCTO", "TIPO", "P. UNIT.", "CANT.", "TOTAL"],
        filas,
        ["<", "<", "<", "<", ">", ">", ">"],
        pie=1 if ventas else 0,
    )

    try:
        with open(ruta, "w", newline="", encoding="utf-8-sig") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()
            for venta in ventas:
                escritor.writerow({
                    "fecha": venta.fecha,
                    "codigo_producto": venta.codigo_producto,
                    "nombre_producto": venta.nombre_producto,
                    "tipo_producto": venta.tipo_producto,
                    "precio_unitario": venta.precio_unitario,
                    "cantidad": venta.cantidad,
                    "total": venta.total,
                })
    except OSError as error:
        print()
        ui.mensaje_error(f"Error al exportar ventas: {error}")
        return False

    print()
    ui.mensaje_ok(f"Ventas exportadas a '{ruta}' ({len(ventas)} registro(s)).")
    return True