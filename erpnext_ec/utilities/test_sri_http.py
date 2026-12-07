"""Pruebas de sri_http contra un servidor HTTP local (no contacta al SRI)."""

import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests

from erpnext_ec.utilities.sri_http import SriRedireccionError, post_sri


class TestPostSri(unittest.TestCase):
	def setUp(self):
		self.respuestas = []
		self.cuerpos = []
		prueba = self

		class Handler(BaseHTTPRequestHandler):
			def _responder(self):
				largo = int(self.headers.get("Content-Length") or 0)
				prueba.cuerpos.append((self.command, self.rfile.read(largo)))
				codigo = prueba.respuestas.pop(0) if prueba.respuestas else 200
				self.send_response(codigo)
				if 300 <= codigo < 400:
					self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/otro")
				self.send_header("Content-Length", "2")
				self.end_headers()
				self.wfile.write(b"ok")

			do_POST = do_GET = _responder

			def log_message(self, *args):
				pass

		self.servidor = HTTPServer(("127.0.0.1", 0), Handler)
		threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
		self.url = f"http://127.0.0.1:{self.servidor.server_port}/ws"

	def tearDown(self):
		self.servidor.shutdown()
		self.servidor.server_close()

	def test_respuesta_normal_un_solo_envio(self):
		self.assertEqual(post_sri(self.url, "<x/>", 5, espera=0).text, "ok")
		self.assertEqual(self.cuerpos, [("POST", b"<x/>")])

	def test_redireccion_se_reintenta_en_la_misma_url(self):
		self.respuestas = [302, 302, 200]
		self.assertEqual(post_sri(self.url, "<x/>", 5, espera=0).status_code, 200)
		# Siempre POST con el cuerpo completo: nunca se sigue la redirección (GET)
		self.assertEqual(self.cuerpos, [("POST", b"<x/>")] * 3)

	def test_redireccion_permanente_lanza_error_claro(self):
		self.respuestas = [302] * 10
		with self.assertRaises(SriRedireccionError):
			post_sri(self.url, "<x/>", 5, intentos=4, espera=0)
		self.assertEqual(len(self.cuerpos), 4)

	def test_error_500_no_se_reintenta(self):
		# El SRI responde los SOAP Fault con 500: se devuelven tal cual
		self.respuestas = [500]
		self.assertEqual(post_sri(self.url, "<x/>", 5, espera=0).status_code, 500)
		self.assertEqual(len(self.cuerpos), 1)

	def test_es_error_de_red(self):
		self.assertTrue(issubclass(SriRedireccionError, requests.exceptions.RequestException))


if __name__ == "__main__":
	unittest.main()
