"""Pruebas de IVA incluido en el precio (no usan base de datos ni el SRI)."""

import unittest
from types import SimpleNamespace as NS

from erpnext_ec.utilities.sri_iva_incluido import separar_iva_incluido


def documento(items, incluido=1, base_total=0, base_net_total=0):
	doc = NS(
		taxes=[NS(included_in_print_rate=incluido)],
		base_total=base_total,
		base_net_total=base_net_total,
	)
	for item in items:
		item.precioUnitario = item.base_price_list_rate
	separar_iva_incluido(doc, items)
	return doc


def linea(qty, lista, rate, amount, neto, descuento=0):
	return NS(
		qty=qty,
		base_price_list_rate=lista,
		base_rate=rate,
		base_amount=amount,
		base_net_amount=neto,
		discount_amount=descuento,
	)


class TestIvaIncluido(unittest.TestCase):
	def cuadra(self, item):
		"""Misma regla del SRI: cantidad * precio unitario - descuento = total de la línea."""
		calculado = item.qty * round(item.precioUnitario, 6) - round(item.qty * item.discount_amount, 2)
		self.assertAlmostEqual(calculado, item.base_net_amount, delta=0.0051)

	def test_factura_rechazada_por_el_sri(self):
		# ACC-SINV-2026-00006: 55 unidades a USD 45 con IVA incluido (error 52)
		items = [linea(17, 45, 45, 765, 665.22), linea(38, 45, 45, 1710, 1486.95)]
		doc = documento(items, base_total=2475, base_net_total=2152.17)
		for item in items:
			self.cuadra(item)
		self.assertEqual(doc.base_total, 2152.17)
		self.assertAlmostEqual(sum(i.base_net_amount for i in items), doc.base_total, places=2)
		self.assertTrue(doc.ivaIncluido)

	def test_con_descuento_por_linea(self):
		item = linea(10, 45, 40, 400, 347.83, descuento=5)
		documento([item])
		self.cuadra(item)
		self.assertAlmostEqual(item.discount_amount, 5 / 1.15, places=3)

	def test_nota_de_credito_cantidades_negativas(self):
		item = linea(-17, 45, 45, -765, -665.22)
		documento([item])
		self.cuadra(item)
		self.assertGreater(item.precioUnitario, 0)

	def test_sin_lista_de_precios_usa_el_precio_de_la_linea(self):
		item = linea(17, 0, 45, 765, 665.22)
		documento([item])
		self.cuadra(item)

	def test_linea_gratuita_no_falla(self):
		item = linea(1, 0, 0, 0, 0)
		documento([item])
		self.assertEqual(item.precioUnitario, 0)

	def test_iva_no_incluido_no_cambia_nada(self):
		item = linea(11, 30, 30, 330, 330)
		doc = documento([item], incluido=0, base_total=330, base_net_total=329)
		self.assertEqual((item.precioUnitario, item.discount_amount, doc.base_total), (30, 0, 330))
		self.assertFalse(doc.ivaIncluido)


if __name__ == "__main__":
	unittest.main()
