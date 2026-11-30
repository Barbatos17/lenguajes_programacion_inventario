# Tech Store: Inventario y control de ventas

Proyecto Final en Python. Es una aplicación de consola para administrar el inventario y las ventas de una tienda de tecnología, con precios en soles (S/).

## Funciones
| Opción | Función |
|---|---|
| 1 | Registrar producto (accesorio, equipo o equipo reacondicionado) |
| 2 | Listar productos por categoría |
| 3 | Buscar producto por código o nombre |
| 4 | Registrar venta con control de stock y comprobante |
| 5 | Reponer stock |
| 6 | Ordenar productos por nombre, precio, stock o código |
| 7 | Detectar stock bajo |
| 8 | Reportes de ventas |
| 9 | Exportar productos a CSV |
| 10 | Exportar ventas a CSV |
| 0 | Salir |

## Requisitos
- Python 3.8 o superior
- No requiere librerías externas

## Ejecución

### 1. Verificar Python
Se necesita Python 3.8 o superior. No hay que instalar librerías adicionales.
```bash
python --version
```

### 2. Descargar el proyecto
Con Git:
```bash
git clone https://github.com/Barbatos17/lenguajes_programacion_inventario.git
cd lenguajes_programacion_inventario
```
Sin Git: en GitHub, seleccionar **Code > Download ZIP**, descomprimir el archivo y abrir una terminal en la carpeta del proyecto.

### 3. Iniciar el programa
```bash
python main.py
```
En IntelliJ IDEA o PyCharm también se puede abrir `main.py` y presionar **Run**.

### 4. Usar el menú
Escribir el número de una opción y presionar **Enter**. Para salir, elegir la opción **0**.

## Pruebas
```bash
python -m unittest test_exportaciones
```

## Estructura
| Archivo | Responsabilidad |
|---|---|
| `main.py` | Menú y ciclo principal |
| `modelos.py` | Clases, inventario y persistencia en JSON |
| `servicios.py` | Entrada de datos, gestión de productos y exportación a CSV |
| `ventas.py` | Caja, comprobante y reportes |
| `ui.py` | Diseño de la salida en consola |
| `test_exportaciones.py` | Pruebas unitarias |
| `datos.json` | Productos y ventas guardados |

## Paradigmas aplicados
- **Orientado a objetos:** clases, herencia simple y múltiple, polimorfismo y sobrecarga con `singledispatchmethod`.
- **Funcional:** `lambda`, `map`, `filter`, `reduce`, closures y funciones como parámetro.
- **Procedimental:** funciones de entrada, validación y menús.

## Datos
- `datos.json` incluye 30 productos y 50 ventas de prueba. Se carga al iniciar y se actualiza mientras se usa el sistema.
- Si el archivo no existe, se cargan 6 productos de ejemplo.
- Las opciones 9 y 10 generan `productos.csv` y `ventas.csv`.

## Limitación conocida
Al reiniciar el programa, una venta con varios productos se muestra como varias ventas separadas.

## Integrantes
| Integrante | Código |
|---|---|
| Chambi Rios Yeira Nikole | U22210035 |
| Espinal Morales Andrés Sebastian | U23330692 |
| Fiestas Mogollón Jheins Smith | U23200913 |
| Nauto Munaylla Josué Alonso | U23261954 |
| Rojas De La Cruz Josué Aldahir | U23236837 |
| Venegas Pacheco Dorcas Medalit | U22322045 |
| Vivas Velasquez Rosa Graciela | U23302290 |
| Zuñiga Salas Alessandro Manuel (líder) | U23230620 |

## Docente
David Huber Lazo