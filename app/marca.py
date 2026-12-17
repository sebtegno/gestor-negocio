"""
Identidad visual de la app, en un solo lugar.

Para ajustar el look a la web de la empresa, alcanza con cambiar los
valores de acá: la interfaz y los PDF los toman de este archivo.
Los colores son una aproximación (azul industrial sobre fondo claro) y
conviene reemplazarlos por los códigos exactos de la marca.
"""

import json

from .rutas import carpeta_datos

NOMBRE_EMPRESA = "BOMBAS LEYS"
SUBTITULO = "Gestión de stock, cotizaciones y facturación"

# --- Colores (formato #RRGGBB) ---
COLOR_OSCURO = "#14213D"       # cabecera, encabezados de tablas
COLOR_ACENTO = "#1F6FB2"       # botones principales, pestaña activa, links
COLOR_ACENTO_HOVER = "#185A92"
COLOR_ACENTO_SUAVE = "#D6E6F5"  # selección de filas, hover suave
COLOR_FONDO = "#F4F6F8"        # fondo general de ventanas
COLOR_FONDO_DIALOGO = "#DFE2E6"  # ventanas emergentes (nueva cotización, perfil, etc.): gris, para distinguirlas
COLOR_TARJETA = "#FFFFFF"      # tarjetas, tablas, campos de texto
COLOR_BORDE = "#D5DBE1"
COLOR_TEXTO = "#1B1F24"        # siempre oscuro, para que nunca se pierda sobre fondo claro
COLOR_TEXTO_SUAVE = "#5F6B76"
COLOR_PELIGRO = "#B3261E"
COLOR_OK = "#2E7D32"

FUENTE = '"Segoe UI", "Helvetica Neue", Arial, sans-serif'

# --- Datos para la cotización tipo "proforma en dólares" (solo se usan en ese modelo) ---
COLOR_SECUNDARIO = "#2E7D32"   # acento secundario en los PDF
DIRECCION = ""
TELEFONO = ""
FIRMA_NOMBRE = ""
FIRMA_CARGO = ""
MODELO_COTIZACION = "estandar"  # "estandar" | "proforma_usd"
CONDICIONES = {                 # texto de las condiciones al pie de la proforma
    "plazo_entrega": "Inmediato",
    "lugar_entrega": "Envío por transporte",
    "forma_pago": "Efectivo / Transferencia",
}


def _cargar_empresa_json() -> None:
    """
    Si junto al programa hay un `empresa.json`, sus valores reemplazan a los de arriba.
    Así cada copia del programa (cada empresa) tiene su nombre, colores y datos
    sin tocar el código. Las claves son los nombres de arriba en minúsculas.
    """
    try:
        ruta = carpeta_datos() / "empresa.json"
        if not ruta.exists():
            return
        datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except Exception:
        return
    permitidas = {
        "NOMBRE_EMPRESA", "SUBTITULO", "COLOR_OSCURO", "COLOR_ACENTO", "COLOR_ACENTO_HOVER",
        "COLOR_ACENTO_SUAVE", "COLOR_SECUNDARIO", "DIRECCION", "TELEFONO", "FIRMA_NOMBRE",
        "FIRMA_CARGO", "MODELO_COTIZACION", "CONDICIONES",
    }
    for clave, valor in datos.items():
        nombre = str(clave).upper()
        if nombre in permitidas:
            if nombre == "CONDICIONES" and isinstance(valor, dict):
                globals()["CONDICIONES"] = {**CONDICIONES, **valor}
            else:
                globals()[nombre] = valor


_cargar_empresa_json()
