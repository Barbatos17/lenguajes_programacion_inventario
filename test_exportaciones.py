import csv
import os
import tempfile
import unittest

import servicios
from modelos import Equipo, Inventario


class ExportacionesTest(unittest.TestCase):
    def setUp(self):
        self.inventario = Inventario()
        self.producto = Equipo(
            codigo="E01",
            nombre="Laptop de prueba",
            precio=100.5,
            stock=4,
            meses_garantia=12,
        )
        self.inventario.agregar(self.producto)
        self.directorio = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.directorio.cleanup()

    def ruta(self, nombre):
        return os.path.join(self.directorio.name, nombre)

    def leer_csv(self, ruta):
        with open(ruta, newline="", encoding="utf-8-sig") as archivo:
            return list(csv.DictReader(archivo))

    def test_exportar_productos_escribe_datos_y_atributos_especificos(self):
        ruta = self.ruta("productos.csv")

        self.assertTrue(servicios.exportar_productos_csv(self.inventario, ruta))

        filas = self.leer_csv(ruta)
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["codigo"], "E01")
        self.assertEqual(filas[0]["tipo"], "Equipo")
        self.assertEqual(filas[0]["meses_garantia"], "12")
        self.assertEqual(filas[0]["meses_uso"], "")

    def test_registrar_venta_actualiza_stock_y_exporta_detalle(self):
        venta = self.inventario.registrar_venta("E01", 2)
        ruta = self.ruta("ventas.csv")

        self.assertEqual(self.producto.stock, 2)
        self.assertEqual(venta.total, 201.0)
        self.assertTrue(servicios.exportar_ventas_csv(self.inventario, ruta))

        filas = self.leer_csv(ruta)
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["codigo_producto"], "E01")
        self.assertEqual(filas[0]["cantidad"], "2")
        self.assertEqual(filas[0]["total"], "201.0")
        self.assertTrue(filas[0]["fecha"])

    def test_venta_invalida_no_modifica_stock_ni_registra_venta(self):
        with self.assertRaises(ValueError):
            self.inventario.registrar_venta("E01", 5)

        self.assertEqual(self.producto.stock, 4)
        self.assertEqual(self.inventario.ventas, [])


if __name__ == "__main__":
    unittest.main()
