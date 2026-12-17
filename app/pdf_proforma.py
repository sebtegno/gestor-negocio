"""
Cotización "proforma" en dólares (modelo usado por Biochem): precios en US$, y al final
el cambio a pesos con el dólar oficial, el IVA y el total en pesos.
"""
from __future__ import annotations

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from . import marca
from .rutas import ruta_logo


def _tipo_cambio(cot) -> float | None:
    for it in cot.items:
        if it.tipo_cambio_usado:
            return float(it.tipo_cambio_usado)
    try:
        from . import cotizador_dolar
        return float(cotizador_dolar.valor_dolar_del_dia().venta)
    except Exception:
        return None


def generar_pdf_proforma_usd(cot, ruta_destino: str) -> None:
    azul = colors.HexColor(marca.COLOR_ACENTO)
    oscuro = colors.HexColor(marca.COLOR_OSCURO)
    verde = colors.HexColor(marca.COLOR_SECUNDARIO)
    gris = colors.HexColor("#F2F5F8")

    base = getSampleStyleSheet()["Normal"]
    normal = ParagraphStyle("n", parent=base, fontSize=9.5, leading=12)
    chico = ParagraphStyle("c", parent=normal, fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"))
    der = ParagraphStyle("d", parent=normal, alignment=2)
    der_neg = ParagraphStyle("dn", parent=der, fontName="Helvetica-Bold")

    tc = _tipo_cambio(cot)
    en_usd = bool(tc)

    doc = SimpleDocTemplate(ruta_destino, pagesize=A4, topMargin=1.4 * cm, bottomMargin=1.4 * cm,
                            leftMargin=1.6 * cm, rightMargin=1.6 * cm,
                            title=f"Cotización {cot.numero}", author=marca.NOMBRE_EMPRESA)
    ancho = A4[0] - 3.2 * cm
    el = []

    # --- Encabezado: logo / nombre a la izquierda, datos a la derecha
    izq = []
    logo = ruta_logo()
    if logo.exists():
        try:
            w, h = ImageReader(str(logo)).getSize()
            alto = 1.9 * cm
            izq = Image(str(logo), width=alto * w / h, height=alto)
        except Exception:
            izq = []
    if not izq:
        izq = Paragraph(f"<font size=20 color='{marca.COLOR_OSCURO}'><b>{marca.NOMBRE_EMPRESA}</b></font>", normal)
    datos = [f"<b>{marca.NOMBRE_EMPRESA}</b>"]
    if marca.DIRECCION:
        datos.append(marca.DIRECCION)
    if marca.TELEFONO:
        datos.append(f"Tel. {marca.TELEFONO}")
    cab = Table([[izq, Paragraph("<br/>".join(datos), der)]], colWidths=[ancho * 0.55, ancho * 0.45])
    cab.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("LINEBELOW", (0, 0), (-1, 0), 2, verde),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    el += [cab, Spacer(1, 0.35 * cm)]

    # --- Datos del cliente
    c = cot.cliente
    loc = " - ".join(x for x in [c.localidad_envio, c.provincia_envio] if x)
    filas = [
        [Paragraph("<b>Cotización Nº:</b>", normal), Paragraph(str(cot.numero), normal),
         Paragraph("<b>Fecha:</b>", normal), Paragraph(f"Bs. As., {cot.fecha.strftime('%d/%m/%Y')}", normal)],
        [Paragraph("<b>Sr./es.:</b>", normal), Paragraph(c.razon_social or "", normal),
         Paragraph("<b>CUIT:</b>", normal), Paragraph(c.cuit or "", normal)],
        [Paragraph("<b>Domicilio:</b>", normal), Paragraph(c.domicilio or "", normal),
         Paragraph("<b>Loc.:</b>", normal), Paragraph(loc, normal)],
        [Paragraph("<b>Tel./fax:</b>", normal), Paragraph(c.telefono or "", normal),
         Paragraph("<b>Mail:</b>", normal), Paragraph(c.email or "", normal)],
    ]
    t = Table(filas, colWidths=[2.9 * cm, ancho * 0.5 - 2.9 * cm, 1.9 * cm, ancho * 0.5 - 1.9 * cm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#B8C4D0")),
                           ("BACKGROUND", (0, 0), (-1, -1), gris), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    el += [t, Spacer(1, 0.3 * cm)]

    # --- Título
    titulo = Table([[Paragraph("<font color='white'><b>Cotización - Dólares Americanos</b></font>"
                               if en_usd else "<font color='white'><b>Cotización</b></font>",
                               ParagraphStyle("t", parent=normal, fontSize=11, alignment=1))]], colWidths=[ancho])
    titulo.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), oscuro), ("TOPPADDING", (0, 0), (-1, -1), 4),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    el.append(titulo)

    # --- Renglones
    mon = "US$" if en_usd else "$"
    cab_t = [Paragraph("<font color='white'><b>Cant.</b></font>", normal), Paragraph("<font color='white'><b>Cód.</b></font>", normal),
             Paragraph("<font color='white'><b>Descripción</b></font>", normal),
             Paragraph(f"<font color='white'><b>V. Unit. ({mon})</b></font>", der),
             Paragraph(f"<font color='white'><b>V. Total ({mon})</b></font>", der)]
    rows = [cab_t]
    subtotal_usd = 0.0
    for it in cot.items:
        factor = (1 - (it.descuento_pct or 0) / 100)
        if en_usd:
            unit = float(it.precio_usd_original) if it.precio_usd_original else it.precio_unitario / tc
        else:
            unit = it.precio_unitario
        total = it.cantidad * unit * factor
        subtotal_usd += total
        rows.append([Paragraph(f"{it.cantidad:g}", normal), Paragraph(it.producto.codigo or "", normal),
                     Paragraph(it.producto.descripcion or "", normal),
                     Paragraph(f"{unit:,.2f}", der), Paragraph(f"{total:,.2f}", der)])
    # Un mínimo de renglones para que la hoja no quede "cortada" si hay pocos
    while len(rows) < 12:
        rows.append(["", "", "", "", ""])
    tabla = Table(rows, colWidths=[1.5 * cm, 2.6 * cm, ancho - 1.5 * cm - 2.6 * cm - 6.0 * cm, 3.0 * cm, 3.0 * cm],
                  repeatRows=1)
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), azul), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C4D0")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, gris]),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    el.append(tabla)
    dias = cot.validez_dias or 15
    el.append(Paragraph(f"<i>Cotización válida por {dias} {"día" if dias == 1 else "días"}</i>", chico))
    el.append(Spacer(1, 0.25 * cm))

    # --- Totales (US$ -> dólar oficial -> $ -> IVA -> total $)
    sub_ars = cot.subtotal_neto
    iva = cot.monto_iva
    tot = cot.total
    if en_usd:
        cabs = ["Sub-total (U$S)", "Dólar oficial", "Sub-total ($)", "IVA" + (" (R.Ins.)" if cot.incluye_iva else " (no incl.)"), "Total ($)"]
        vals = [f"{subtotal_usd:,.2f}", f"{tc:,.2f}", f"{sub_ars:,.2f}", f"{iva:,.2f}", f"{tot:,.2f}"]
    else:
        cabs = ["Sub-total ($)", "IVA" + (" (R.Ins.)" if cot.incluye_iva else " (no incl.)"), "Total ($)"]
        vals = [f"{sub_ars:,.2f}", f"{iva:,.2f}", f"{tot:,.2f}"]
    n = len(cabs)
    tt = Table([[Paragraph(f"<font color='white'><b>{x}</b></font>", ParagraphStyle("tc", parent=normal, alignment=1)) for x in cabs],
                [Paragraph(f"<b>{v}</b>", ParagraphStyle("tv", parent=normal, alignment=1, fontSize=10.5)) for v in vals]],
               colWidths=[ancho / n] * n)
    tt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), oscuro), ("BACKGROUND", (-1, 1), (-1, 1), colors.HexColor("#E3F2CC")),
                            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#B8C4D0")),
                            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C4D0")),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 5),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    el += [tt, Spacer(1, 0.4 * cm)]

    # --- Condiciones + firma
    cond = marca.CONDICIONES
    izq = [
        Paragraph(f"<b>Plazo de entrega:</b> {cond.get('plazo_entrega', '')}", normal),
        Paragraph(f"<b>Lugar de entrega:</b> {cond.get('lugar_entrega', '')}", normal),
        Paragraph(f"<b>Forma de pago:</b> {cond.get('forma_pago', '')}", normal),
        Paragraph(f"<b>Observaciones:</b> {cot.notas or ''}", normal),
    ]
    firma = []
    if marca.FIRMA_NOMBRE:
        firma.append(Paragraph(f"<b>{marca.FIRMA_NOMBRE}</b>", ParagraphStyle("f", parent=normal, alignment=1, fontSize=11)))
    if marca.FIRMA_CARGO:
        firma.append(Paragraph(marca.FIRMA_CARGO, ParagraphStyle("f2", parent=chico, alignment=1)))
    pie = Table([[izq, firma]], colWidths=[ancho * 0.66, ancho * 0.34])
    pie.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                             ("BOX", (1, 0), (1, 0), 0.6, colors.HexColor("#B8C4D0")),
                             ("TOPPADDING", (1, 0), (1, 0), 20), ("BOTTOMPADDING", (1, 0), (1, 0), 8)]))
    el.append(pie)

    doc.build(el)
