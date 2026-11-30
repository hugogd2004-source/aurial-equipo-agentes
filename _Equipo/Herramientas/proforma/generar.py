#!/usr/bin/env python3
"""Generador de facturas proforma.

  python3 generar.py datos.json            Valida, calcula, genera HTML + PDF
  python3 generar.py datos.json --check    Solo dice qué datos faltan
  python3 generar.py datos.json --no-pdf   Genera solo el HTML

Los importes se calculan aquí con Decimal (nunca a mano). El emisor se lee de
_Equipo/Datos/emisores/<clave>.json; el cliente y los conceptos, del JSON de datos.
"""
import argparse
import base64
import datetime as dt
import html
import json
import re
import subprocess
import sys
import unicodedata
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
EMISORES = RAIZ / "_Equipo" / "Datos" / "emisores"
SALIDA = RAIZ / "Aurial" / "Proformas"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
C = Decimal("0.01")

CAMPOS_EMISOR = ["nombre_fiscal", "nif", "direccion", "email"]
CAMPOS_CLIENTE = ["nombre", "nif", "direccion"]
CAMPOS_LINEA = ["descripcion", "cantidad", "precio"]


def d(x):
    return Decimal(str(x)).quantize(C, ROUND_HALF_UP) if x not in (None, "") else Decimal("0")


def eur(x):
    s = f"{d(x):,.2f}"  # 1,234.56
    return s.replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def pct(x):
    x = Decimal(str(x))
    return (f"{x:.2f}".rstrip("0").rstrip(".")).replace(".", ",") + " %"


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "-", t).strip("-")[:40] or "cliente"


def vacio(v):
    return v is None or (isinstance(v, str) and (not v.strip() or v.strip().upper().startswith("PENDIENTE")))


def cargar(datos_path):
    datos = json.loads(Path(datos_path).read_text(encoding="utf-8"))
    clave = datos.get("emisor", "aurial")
    emisor = {}
    if isinstance(clave, str):
        p = EMISORES / f"{clave}.json"
        if p.exists():
            emisor = json.loads(p.read_text(encoding="utf-8"))
    else:
        emisor = clave
    emisor.update(datos.get("emisor_override", {}))
    return datos, emisor


def faltan(datos, emisor):
    f = []
    for c in CAMPOS_EMISOR:
        if vacio(emisor.get(c)):
            f.append(f"emisor.{c}")
    if datos.get("forma_pago", {}).get("metodo", "transferencia") == "transferencia" and vacio(emisor.get("iban")):
        f.append("emisor.iban (pago por transferencia)")
    cli = datos.get("cliente", {})
    for c in CAMPOS_CLIENTE:
        if vacio(cli.get(c)):
            f.append(f"cliente.{c}")
    lineas = datos.get("lineas") or []
    if not lineas:
        f.append("lineas (al menos un concepto)")
    for i, l in enumerate(lineas, 1):
        for c in CAMPOS_LINEA:
            if vacio(l.get(c)) and l.get(c) != 0:
                f.append(f"lineas[{i}].{c}")
    if vacio(datos.get("irpf")) and datos.get("irpf") != 0:
        f.append("irpf (porcentaje de retención; 0 si no aplica)")
    return f


def carpeta_salida(emisor, fecha):
    """Cada emisor numera en su propia carpeta: Aurial en Aurial/Proformas, un cliente en la suya."""
    base = RAIZ / emisor["carpeta_salida"] if emisor.get("carpeta_salida") else SALIDA
    return base / str(fecha.year)


def siguiente_numero(fecha, carpeta):
    anio = fecha.year
    n = 0
    if carpeta.exists():
        for p in carpeta.glob(f"PF-{anio}-*"):
            m = re.match(rf"PF-{anio}-(\d+)", p.name)
            if m:
                n = max(n, int(m.group(1)))
    return f"PF-{anio}-{n + 1:03d}"


def calcular(datos):
    iva_def = datos.get("iva_defecto", 21)
    filas, bases_iva = [], {}
    for l in datos["lineas"]:
        cant = Decimal(str(l["cantidad"]))
        precio = Decimal(str(l["precio"]))
        dto = Decimal(str(l.get("descuento", 0)))
        iva = Decimal(str(l.get("iva", iva_def)))
        importe = (cant * precio * (1 - dto / 100)).quantize(C, ROUND_HALF_UP)
        filas.append({**l, "_cant": cant, "_precio": precio, "_dto": dto, "_iva": iva, "_importe": importe})
        bases_iva[iva] = bases_iva.get(iva, Decimal("0")) + importe
    base = sum(bases_iva.values(), Decimal("0"))
    cuotas = {k: (v * k / 100).quantize(C, ROUND_HALF_UP) for k, v in bases_iva.items()}
    irpf_pct = Decimal(str(datos.get("irpf", 0)))
    irpf = (base * irpf_pct / 100).quantize(C, ROUND_HALF_UP)
    total = base + sum(cuotas.values(), Decimal("0")) - irpf
    return filas, bases_iva, cuotas, base, irpf_pct, irpf, total


def logo_data_uri(emisor):
    ruta = emisor.get("logo")
    if not ruta:
        return ""
    p = (RAIZ / ruta) if not Path(ruta).is_absolute() else Path(ruta)
    if not p.exists():
        return ""
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/svg+xml"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def render(datos, emisor, numero, fecha, calc):
    filas, bases_iva, cuotas, base, irpf_pct, irpf, total = calc
    e = lambda x: html.escape(str(x or ""))
    cli = datos["cliente"]
    color = emisor.get("color", "#1f3a5f")
    validez = int(datos.get("validez_dias", 30))
    fv = fecha + dt.timedelta(days=validez)
    fp = datos.get("forma_pago", {})
    logo = logo_data_uri(emisor)

    lineas_html = "".join(
        f"<tr><td><b>{e(f['descripcion'])}</b>{('<br><span class=det>' + e(f['detalle']) + '</span>') if f.get('detalle') else ''}</td>"
        f"<td class=n>{e(str(f['_cant']).rstrip('0').rstrip('.') if '.' in str(f['_cant']) else f['_cant'])}</td>"
        f"<td class=n>{eur(f['_precio'])}</td>"
        f"<td class=n>{pct(f['_dto']) if f['_dto'] else '—'}</td>"
        f"<td class=n>{pct(f['_iva'])}</td>"
        f"<td class=n>{eur(f['_importe'])}</td></tr>"
        for f in filas
    )
    tot_html = f"<tr><td>Base imponible</td><td class=n>{eur(base)}</td></tr>"
    for k in sorted(bases_iva):
        tot_html += f"<tr><td>IVA {pct(k)} sobre {eur(bases_iva[k])}</td><td class=n>{eur(cuotas[k])}</td></tr>"
    if irpf_pct:
        tot_html += f"<tr><td>Retención IRPF {pct(irpf_pct)}</td><td class=n>−{eur(irpf)}</td></tr>"
    tot_html += f"<tr class=total><td>Total</td><td class=n>{eur(total)}</td></tr>"

    pago = []
    if fp.get("metodo", "transferencia") == "transferencia":
        pago.append(f"Transferencia bancaria a <b>{e(emisor.get('iban'))}</b>" + (f" ({e(emisor.get('banco'))})" if emisor.get("banco") else ""))
    else:
        pago.append(e(fp.get("metodo")))
    if fp.get("anticipo"):
        ant = (total * Decimal(str(fp["anticipo"])) / 100).quantize(C, ROUND_HALF_UP)
        pago.append(f"{pct(fp['anticipo'])} por adelantado ({eur(ant)}) y el resto ({eur(total - ant)}) {e(fp.get('resto', 'a la entrega'))}")
    if fp.get("plazo"):
        pago.append(e(fp["plazo"]))
    condiciones = [f"Validez de la oferta: {validez} días (hasta el {fv.strftime('%d/%m/%Y')})."]
    if datos.get("plazo_entrega"):
        condiciones.append(f"Plazo de entrega: {e(datos['plazo_entrega'])}.")
    for n in datos.get("notas", []):
        condiciones.append(e(n))

    em_lineas = [emisor.get("nif") and f"NIF {e(emisor['nif'])}", e(emisor.get("direccion")),
                 " · ".join(x for x in [e(emisor.get("email")), e(emisor.get("telefono")), e(emisor.get("web"))] if x)]
    cli_lineas = [cli.get("nif") and f"NIF/CIF {e(cli['nif'])}", e(cli.get("direccion")),
                  cli.get("contacto") and f"Att.: {e(cli['contacto'])}", e(cli.get("email"))]

    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{e(numero)} · {e(cli['nombre'])}</title>
<style>
@page{{size:A4;margin:18mm 16mm}}
*{{box-sizing:border-box}}body{{font:10.5pt/1.45 -apple-system,"Helvetica Neue",Arial,sans-serif;color:#1c2430;margin:0}}
.top{{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;border-bottom:3px solid {color};padding-bottom:14px}}
.top img{{max-height:56px;max-width:180px}}.em b{{font-size:13pt}}.em div,.cli div{{color:#4a5565}}
.tit{{text-align:right}}.tit h1{{margin:0;font-size:20pt;letter-spacing:.04em;color:{color}}}.tit p{{margin:2px 0;color:#4a5565}}
.cols{{display:flex;gap:24px;margin:18px 0}}.cols>div{{flex:1}}.lbl{{font-size:8pt;text-transform:uppercase;letter-spacing:.1em;color:#7a8594;font-weight:700;margin-bottom:4px}}
table{{width:100%;border-collapse:collapse}}th{{font-size:8pt;text-transform:uppercase;letter-spacing:.06em;color:#7a8594;text-align:left;border-bottom:1px solid #cfd6df;padding:6px 4px}}
td{{padding:8px 4px;border-bottom:1px solid #e6eaef;vertical-align:top}}.n{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}
th.n{{text-align:right}}.det{{color:#5a6574;font-size:9.5pt}}
.tot{{width:52%;margin:14px 0 0 auto}}.tot td{{border:0;padding:4px}}.tot .total td{{border-top:2px solid {color};font-size:13pt;font-weight:700;padding-top:8px}}
.box{{margin-top:20px;padding:12px 14px;background:#f4f6f9;border-radius:6px}}.box ul{{margin:4px 0 0;padding-left:18px}}
.aviso{{margin-top:22px;font-size:8.5pt;color:#7a8594;border-top:1px solid #e6eaef;padding-top:8px}}
</style></head><body>
<div class="top"><div class="em">{f'<img src="{logo}" alt=""><br>' if logo else ''}<b>{e(emisor.get('nombre_comercial') or emisor.get('nombre_fiscal'))}</b>
{('<div>' + e(emisor.get('nombre_fiscal')) + '</div>') if emisor.get('nombre_comercial') else ''}{''.join(f'<div>{x}</div>' for x in em_lineas if x)}</div>
<div class="tit"><h1>FACTURA PROFORMA</h1><p><b>Nº {e(numero)}</b></p><p>Fecha: {fecha.strftime('%d/%m/%Y')}</p><p>Válida hasta: {fv.strftime('%d/%m/%Y')}</p></div></div>
<div class="cols"><div class="cli"><div class="lbl">Cliente</div><b>{e(cli['nombre'])}</b>{''.join(f'<div>{x}</div>' for x in cli_lineas if x)}</div>
{('<div><div class="lbl">Asunto</div>' + e(datos.get('asunto')) + '</div>') if datos.get('asunto') else ''}</div>
<table><tr><th>Concepto</th><th class="n">Cant.</th><th class="n">Precio</th><th class="n">Dto.</th><th class="n">IVA</th><th class="n">Importe</th></tr>{lineas_html}</table>
<table class="tot">{tot_html}</table>
<div class="box"><div class="lbl">Forma de pago</div><ul>{''.join(f'<li>{x}</li>' for x in pago)}</ul></div>
<div class="box"><div class="lbl">Condiciones</div><ul>{''.join(f'<li>{x}</li>' for x in condiciones)}</ul></div>
<div class="aviso">Documento sin validez fiscal. Esta factura proforma es una oferta previa y no sustituye a la factura definitiva, que se emitirá al confirmarse la operación.</div>
</body></html>"""


def render_factura_n8n(datos, emisor, numero, fecha, calc):
    """Estilo de las facturas que generan los workflows n8n de clientes (cabecera con logo
    redondo, barra de título oscura y color de acento del emisor). Todo dato sale del emisor."""
    filas, bases_iva, cuotas, base, irpf_pct, irpf, total = calc
    e = lambda x: html.escape(str(x or ""))
    cli = datos["cliente"]
    acento = emisor.get("color", "#E8843A")
    validez = int(datos.get("validez_dias", 30))
    fv = fecha + dt.timedelta(days=validez)
    fp = datos.get("forma_pago", {})
    logo = logo_data_uri(emisor)
    hay_dto = any(f["_dto"] for f in filas)
    ivas = sorted(bases_iva)

    def cant(f):
        c = str(f["_cant"]).rstrip("0").rstrip(".") if "." in str(f["_cant"]) else str(f["_cant"])
        return f"{c} {e(f['unidad'])}" if f.get("unidad") else c

    lineas_html = "".join(
        f"<tr><td><b>{e(f['descripcion'])}</b>"
        + "".join(f"<div class='det'>{e(x)}</div>" for x in (f["detalle"] if isinstance(f.get("detalle"), list) else [f.get("detalle")]) if x)
        + f"</td><td class='c'>{cant(f)}</td><td class='n'>{eur(f['_precio'])}</td>"
        + (f"<td class='n'>{pct(f['_dto']) if f['_dto'] else '—'}</td>" if hay_dto else "")
        + f"<td class='n imp'>{eur(f['_importe'])}</td></tr>"
        for f in filas
    )
    tot = f"<tr><td>Base imponible</td><td>{eur(base)}</td></tr>"
    for k in ivas:
        etiqueta = f"IVA ({pct(k).replace(' ', '')})" if len(ivas) == 1 else f"IVA {pct(k)} sobre {eur(bases_iva[k])}"
        tot += f"<tr class='iva-row'><td>{etiqueta}</td><td>{eur(cuotas[k])}</td></tr>"
    if irpf_pct:
        tot += f"<tr><td>Retención IRPF ({pct(irpf_pct).replace(' ', '')})</td><td>−{eur(irpf)}</td></tr>"
    tot += f"<tr class='total-row'><td>TOTAL</td><td>{eur(total)}</td></tr>"

    pago = []
    if fp.get("metodo", "transferencia") == "transferencia":
        pago.append("<strong>Forma de pago:</strong> Transferencia bancaria")
        pago.append(f"<strong>IBAN:</strong> {e(emisor.get('iban'))}" + (f" ({e(emisor.get('banco'))})" if emisor.get("banco") else ""))
        pago.append(f"<strong>Titular:</strong> {e(emisor.get('nombre_fiscal'))}")
    else:
        pago.append(f"<strong>Forma de pago:</strong> {e(fp.get('metodo'))}")
    if fp.get("anticipo"):
        ant = (total * Decimal(str(fp["anticipo"])) / 100).quantize(C, ROUND_HALF_UP)
        pago.append(f"{pct(fp['anticipo'])} por adelantado ({eur(ant)}) y el resto ({eur(total - ant)}) {e(fp.get('resto', 'a la entrega'))}")
    if fp.get("plazo"):
        pago.append(e(fp["plazo"]))
    if fp.get("concepto"):
        pago.append(f"<strong>Concepto de la transferencia:</strong> {e(fp['concepto'])}")
    # La validez ya figura en «Datos de la proforma»; el bloque de condiciones solo sale si hay algo más
    condiciones = ([e(datos["plazo_entrega"])] if datos.get("plazo_entrega") else []) + [e(n) for n in datos.get("notas", [])]

    nombre = emisor.get("nombre_comercial") or emisor.get("nombre_fiscal")
    em = [emisor.get("nombre_comercial") and emisor.get("nombre_fiscal"), emisor.get("nif") and f"NIF: {emisor['nif']}",
          emisor.get("direccion"), emisor.get("telefono") and f"Tel: {emisor['telefono']}", emisor.get("email"), emisor.get("web")]
    cli_p = [("Nombre", cli.get("nombre")), ("NIF/CIF", cli.get("nif")), ("Dirección", cli.get("direccion")),
             ("Contacto", cli.get("contacto")), ("Email", cli.get("email"))]
    doc_p = [("Nº Proforma", numero), ("Fecha emisión", fecha.strftime("%d/%m/%Y")), ("Válida hasta", fv.strftime("%d/%m/%Y"))]
    doc_p += [(k, v) for k, v in (datos.get("datos_extra") or {}).items()]
    p = lambda pares: "".join(f"<p><strong>{e(k)}:</strong> {e(v)}</p>" for k, v in pares if v)

    return f"""<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><title>{e(numero)} · {e(cli['nombre'])}</title>
<style>
@page {{ size: A4; margin: 0; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:Arial,sans-serif; color:#333; padding:40px; font-size:13px; -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
.header {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:26px; border-bottom:3px solid #1a1a1a; padding-bottom:20px; }}
.logo {{ width:100px; height:100px; border-radius:50%; object-fit:cover; }}
.empresa-info {{ text-align:right; }}
.empresa-nombre {{ font-size:22px; font-weight:bold; color:#1a1a1a; }}
.empresa-sub {{ font-size:11px; color:{acento}; font-weight:bold; letter-spacing:1px; margin-bottom:6px; }}
.empresa-info p {{ font-size:12px; color:#555; line-height:1.7; }}
.titulo {{ background:#1a1a1a; color:{acento}; text-align:center; padding:10px; font-size:20px; font-weight:bold; letter-spacing:3px; margin-bottom:22px; border-radius:4px; }}
.datos-grid {{ display:flex; gap:24px; margin-bottom:22px; }}
.datos-box {{ flex:1; background:#f9f9f9; border:1px solid #e0e0e0; border-radius:6px; padding:14px; }}
h3 {{ font-size:10px; font-weight:bold; color:{acento}; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px; border-bottom:1px solid #e0e0e0; padding-bottom:5px; }}
.datos-box p {{ font-size:12px; color:#444; line-height:1.8; }}
table {{ width:100%; border-collapse:collapse; margin-bottom:16px; }}
thead tr {{ background:#1a1a1a; color:white; }}
thead th {{ padding:10px 12px; text-align:left; font-size:12px; }}
th.c, td.c {{ text-align:center; white-space:nowrap; }} th.n, td.n {{ text-align:right; white-space:nowrap; }}
tbody tr {{ border-bottom:1px solid #eee; }}
tbody td {{ padding:10px 12px; font-size:12px; color:#444; vertical-align:top; }}
td.imp {{ font-weight:bold; }}
.det {{ font-size:11px; color:#777; line-height:1.5; margin-top:2px; }}
.totales {{ width:280px; margin-left:auto; border:1px solid #e0e0e0; border-radius:6px; overflow:hidden; border-collapse:separate; border-spacing:0; }}
.totales tr td {{ padding:9px 14px; font-size:13px; }}
.totales tr td:last-child {{ text-align:right; white-space:nowrap; }}
.totales tr:not(:last-child) td {{ border-bottom:1px solid #eee; }}
.total-row {{ background:#1a1a1a; }}
.total-row td {{ color:white !important; font-weight:bold; font-size:15px; }}
.iva-row td {{ color:{acento}; font-weight:bold; }}
.pago-box {{ margin-top:16px; background:#fff8f0; border:1px solid #f3d9c2; border-radius:6px; padding:14px; }}
.pago-box p, .pago-box li {{ font-size:12px; color:#555; line-height:1.7; }}
.pago-box ul {{ padding-left:16px; }}
.footer {{ margin-top:24px; text-align:center; font-size:10px; color:#999; border-top:1px solid #eee; padding-top:12px; line-height:1.6; }}
</style></head><body>
<div class='header'>
  {f"<img src='{logo}' class='logo' alt='{e(nombre)}'/>" if logo else '<div></div>'}
  <div class='empresa-info'>
    {f"<div class='empresa-sub'>{e(emisor['subtitulo'])}</div>" if emisor.get('subtitulo') else ''}
    <div class='empresa-nombre'>{e(nombre)}</div>
    {''.join(f'<p>{e(x)}</p>' for x in em if x)}
  </div>
</div>
<div class='titulo'>FACTURA PROFORMA</div>
<div class='datos-grid'>
  <div class='datos-box'><h3>Datos del cliente</h3>{p(cli_p)}</div>
  <div class='datos-box'><h3>Datos de la proforma</h3>{p(doc_p)}</div>
</div>
<table>
  <thead><tr><th>Concepto</th><th class='c'>Unidades</th><th class='n'>Precio unit.</th>{"<th class='n'>Dto.</th>" if hay_dto else ''}<th class='n'>Importe</th></tr></thead>
  <tbody>{lineas_html}</tbody>
</table>
<table class='totales'>{tot}</table>
<div class='pago-box'><h3>Información de pago</h3>{''.join(f'<p>{x}</p>' for x in pago)}</div>
{("<div class='pago-box'><h3>Condiciones</h3><ul>" + ''.join(f'<li>{x}</li>' for x in condiciones) + '</ul></div>') if condiciones else ''}
<div class='footer'>
  Documento sin validez fiscal. Esta factura proforma es una oferta previa y no sustituye a la factura definitiva, que se emitirá al realizarse el servicio.<br>
  {e(nombre)} · {e(emisor.get('direccion'))}{(' · Tel: ' + e(emisor['telefono'])) if emisor.get('telefono') else ''} · {e(numero)}
</div>
</body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("datos")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--salida", help="Carpeta de salida (por defecto Aurial/Proformas/<año>)")
    a = ap.parse_args()

    datos, emisor = cargar(a.datos)
    f = faltan(datos, emisor)
    if a.check or f:
        print(json.dumps({"listo": not f, "faltan": f}, ensure_ascii=False, indent=2))
        sys.exit(0 if not f else 2)

    fecha = dt.date.fromisoformat(datos["fecha"]) if datos.get("fecha") else dt.date.today()
    carpeta = Path(a.salida) if a.salida else carpeta_salida(emisor, fecha)
    numero = datos.get("numero") or siguiente_numero(fecha, carpeta)
    calc = calcular(datos)
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f"{numero}_{slug(datos['cliente']['nombre'])}"
    html_path = carpeta / f"{nombre}.html"
    pintar = render_factura_n8n if emisor.get("estilo") == "factura_n8n" else render
    html_path.write_text(pintar(datos, emisor, numero, fecha, calc), encoding="utf-8")
    (carpeta / f"{nombre}.json").write_text(json.dumps({**datos, "numero": numero, "fecha": fecha.isoformat()}, ensure_ascii=False, indent=2), encoding="utf-8")

    pdf_path = None
    if not a.no_pdf and Path(CHROME).exists():
        pdf_path = carpeta / f"{nombre}.pdf"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                       check=True, capture_output=True, timeout=60)
    _, _, cuotas, base, _, irpf, total = calc
    print(json.dumps({"listo": True, "numero": numero, "base": str(base), "iva": str(sum(cuotas.values(), Decimal('0'))),
                      "irpf": str(irpf), "total": str(total), "html": str(html_path), "pdf": str(pdf_path) if pdf_path else None},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
