"""Envío HTTP a los servicios web del SRI.

El balanceador de cel.sri.gob.ec responde a veces un 302 hacia una IP que no
contesta (visto el 2026-12-07). Si se sigue esa redirección, requests cambia el
POST por un GET, pierde el cuerpo SOAP y termina en timeout, aunque el SRI ya
haya autorizado el comprobante. Por eso no se siguen redirecciones: se repite
la misma petición a la URL original.
"""

import time

import requests

INTENTOS = 4
ESPERA_SEG = 1


class SriRedireccionError(requests.exceptions.RequestException):
	"""El SRI respondió con una redirección en todos los intentos."""


def post_sri(api_url, body, timeout, intentos=INTENTOS, espera=ESPERA_SEG):
	"""POST SOAP al SRI sin seguir redirecciones.

	Sólo se reintenta ante una redirección: en ese caso el servicio no llegó a
	procesar la petición. Un timeout o un error 5xx se deja pasar, porque el
	SRI pudo haber recibido el comprobante.
	"""
	for intento in range(1, intentos + 1):
		response = requests.post(
			api_url,
			data=body,
			verify=False,
			stream=True,
			headers={"Content-Type": "text/xml"},
			timeout=timeout,
			allow_redirects=False,
		)
		if not 300 <= response.status_code < 400:
			return response

		destino = response.headers.get("Location")
		response.close()
		if intento < intentos:
			time.sleep(espera)

	raise SriRedireccionError(
		f"El SRI respondió con una redirección a {destino} en {intentos} intentos seguidos ({api_url}). "
		"Es una falla temporal del SRI; vuelva a intentar en unos minutos."
	)
