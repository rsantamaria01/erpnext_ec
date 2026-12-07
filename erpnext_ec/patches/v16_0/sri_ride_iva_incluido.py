# -*- coding: utf-8 -*-
# Recarga el HTML del RIDE de factura y nota de crédito: con IVA incluido en el
# precio, el precio unitario y el descuento se imprimen sin IVA, igual que en el
# XML autorizado. Solo actualiza los formatos que ya existen; no crea ninguno.

import os

import frappe

FORMATOS = {
	"Factura SRI": "sales_invoice_sri_ride.html",
	"Nota de Crédito SRI": "credit_note_sri_ride.html",
}


def execute():
	carpeta = os.path.join(frappe.get_app_path("erpnext_ec"), "public", "jinja")
	for nombre, archivo in FORMATOS.items():
		if not frappe.db.exists("Print Format", nombre):
			continue
		with open(os.path.join(carpeta, archivo), encoding="utf-8") as f:
			html = f.read()
		frappe.db.set_value("Print Format", nombre, "html", html, update_modified=True)
	frappe.clear_cache(doctype="Print Format")
