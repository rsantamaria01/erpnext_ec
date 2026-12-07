"""Facturas con el IVA incluido en el precio (included_in_print_rate).

El SRI exige precios y totales sin impuestos. Con IVA incluido, ERPNext guarda
en rate, amount y total los valores CON IVA y sólo los campos net_* vienen sin
impuestos. Si se envían los primeros, el SRI rechaza con el error 52 (ERROR EN
DIFERENCIAS), como pasó con ACC-SINV-2026-00006.
"""


def separar_iva_incluido(doc, items):
	"""Deja precioUnitario, discount_amount y base_total sin IVA.

	No cambia nada si ningún impuesto está incluido en el precio.
	"""
	doc.ivaIncluido = any(int(getattr(t, "included_in_print_rate", 0) or 0) for t in (doc.taxes or []))
	if not doc.ivaIncluido:
		return

	for item in items:
		factor = item.base_net_amount / item.base_amount if item.base_amount else 1
		item.precioUnitario = (item.base_price_list_rate or item.base_rate or 0) * factor
		item.discount_amount = (item.discount_amount or 0) * factor

	doc.base_total = doc.base_net_total
