#!/usr/bin/env python3
"""Control Glass del Equipo Aurial.

  log    Registra una acción de un agente en registro.jsonl
  panel  Genera panel.html con agentes, misiones, actividad, evals y salud del Feature Map
  rutas  Lista las rutas del Feature Map y si existen

Sin dependencias externas.
"""
import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
EQUIPO = RAIZ / "_Equipo"
REGISTRO = EQUIPO / "Control" / "registro.jsonl"
PANEL = EQUIPO / "Control" / "panel.html"
FEATURE_MAP = EQUIPO / "FEATURE_MAP.md"
HISTORIAL_EVALS = EQUIPO / "Evals" / "resultados" / "historial.jsonl"
TIPOS = {"tarea", "delegacion", "mision", "rutina", "borrador", "autocorreccion", "eval", "error"}
PREFIJOS_RUTA = (".claude/", "_Equipo/", "_Contexto/", "_Marca/", "_Conocimiento/", "Aurial/")


def ahora():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def leer_jsonl(ruta):
    if not ruta.exists():
        return []
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea:
            continue
        try:
            filas.append(json.loads(linea))
        except json.JSONDecodeError:
            continue
    return filas


def frontmatter(ruta):
    """Lee el bloque --- clave: valor --- del principio de un .md."""
    texto = ruta.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---", texto, re.S)
    datos = {}
    if not m:
        return datos
    for linea in m.group(1).splitlines():
        if ":" in linea and not linea.startswith(" "):
            k, v = linea.split(":", 1)
            datos[k.strip()] = v.strip().strip('"')
    return datos


def rutas_feature_map():
    """Rutas entre backticks del Feature Map que apuntan a archivos del proyecto."""
    if not FEATURE_MAP.exists():
        return []
    vistas, salida = set(), []
    for bloque in re.findall(r"`([^`]+)`", FEATURE_MAP.read_text(encoding="utf-8")):
        ruta = bloque.split(" ")[0] if not bloque.startswith("Aurial/") else bloque
        ruta = ruta.split(" →")[0].strip()
        if not ruta.startswith(PREFIJOS_RUTA) or ruta in vistas:
            continue
        vistas.add(ruta)
        salida.append((ruta, (RAIZ / ruta).exists()))
    return salida


# ---------- comandos ----------

def cmd_log(a):
    if a.tipo not in TIPOS:
        sys.exit(f"Tipo no válido: {a.tipo}. Usa uno de: {', '.join(sorted(TIPOS))}")
    evento = {
        "ts": ahora(),
        "agente": a.agente,
        "tipo": a.tipo,
        "resumen": a.resumen,
        "estado": a.estado,
    }
    if a.ref:
        evento["ref"] = a.ref
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    with REGISTRO.open("a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False) + "\n")
    print(f"OK registrado: [{a.agente}] {a.tipo} — {a.resumen}")


def cmd_rutas(_a):
    rotas = 0
    for ruta, existe in rutas_feature_map():
        print(("OK   " if existe else "ROTA ") + ruta)
        rotas += 0 if existe else 1
    print(f"\n{rotas} rutas rotas")
    sys.exit(1 if rotas else 0)


def misiones():
    salida = []
    for p in sorted((EQUIPO / "Misiones").glob("M-*.md")):
        fm = frontmatter(p)
        fm["_archivo"] = p.name
        salida.append(fm)
    return salida


def agentes():
    salida = []
    for p in sorted((RAIZ / ".claude" / "agents").glob("*.md")):
        fm = frontmatter(p)
        desc = fm.get("description", "").replace("\\n", "\n").split("\n")[0]
        salida.append({"nombre": fm.get("name", p.stem), "desc": desc[:140], "tipo": "subagente"})
    for nombre in ("director", "asistente", "evals"):
        p = RAIZ / ".claude" / "commands" / f"{nombre}.md"
        if p.exists():
            salida.insert(0, {"nombre": f"/{nombre}", "desc": frontmatter(p).get("description", ""), "tipo": "chat"})
    return salida


def ultimo_eval_por_caso():
    ultimo = {}
    for fila in leer_jsonl(HISTORIAL_EVALS):
        ultimo[fila.get("caso")] = fila
    return list(ultimo.values())


def e(x):
    return html.escape(str(x if x is not None else ""))


def cmd_panel(_a):
    eventos = leer_jsonl(REGISTRO)
    hace7 = dt.datetime.now().astimezone() - dt.timedelta(days=7)

    def reciente(ev):
        try:
            return dt.datetime.fromisoformat(ev["ts"]) >= hace7
        except (KeyError, ValueError):
            return False

    ev7 = [ev for ev in eventos if reciente(ev)]
    mis = misiones()
    activas = [m for m in mis if m.get("estado", "").lower() in ("activa", "en_curso", "bloqueada")]
    evals = ultimo_eval_por_caso()
    notas = [float(x["nota"]) for x in evals if isinstance(x.get("nota"), (int, float))]
    media = f"{sum(notas)/len(notas):.1f}" if notas else "—"
    suspendidas = [x for x in evals if not x.get("aprobado")]
    rutas = rutas_feature_map()
    rotas = [r for r, ok in rutas if not ok]

    kpis = [
        ("Acciones 7 días", len(ev7)),
        ("Borradores 7 días", sum(1 for ev in ev7 if ev.get("tipo") == "borrador")),
        ("Misiones activas", len(activas)),
        ("Nota media evals", media),
        ("Evals suspendidas", len(suspendidas)),
        ("Rutas rotas en el mapa", len(rotas)),
    ]

    filas_mis = "".join(
        f"<tr><td>{e(m.get('id', m['_archivo']))}</td><td>{e(m.get('titulo'))}</td><td>{e(m.get('responsable'))}</td>"
        f"<td><span class='pill {e(m.get('estado','').lower())}'>{e(m.get('estado'))}</span></td><td>{e(m.get('fecha_limite'))}</td></tr>"
        for m in mis
    ) or "<tr><td colspan='5' class='vacio'>Sin misiones todavía</td></tr>"

    filas_ev = "".join(
        f"<tr><td class='mono'>{e(ev.get('ts','')[:16].replace('T',' '))}</td><td>{e(ev.get('agente'))}</td>"
        f"<td><span class='pill'>{e(ev.get('tipo'))}</span></td><td>{e(ev.get('resumen'))}</td>"
        f"<td><span class='pill {e(ev.get('estado'))}'>{e(ev.get('estado'))}</span></td></tr>"
        for ev in reversed(eventos[-60:])
    ) or "<tr><td colspan='5' class='vacio'>Sin actividad registrada</td></tr>"

    filas_evals = "".join(
        f"<tr><td class='mono'>{e(x.get('caso'))}</td><td>{e(x.get('objetivo'))}</td><td>{e(x.get('nota'))}</td>"
        f"<td><span class='pill {'ok' if x.get('aprobado') else 'fallo'}'>{'aprobado' if x.get('aprobado') else 'suspendido'}</span></td>"
        f"<td class='mono'>{e(x.get('ts','')[:10])}</td><td>{e(x.get('motivo'))}</td></tr>"
        for x in sorted(evals, key=lambda r: (bool(r.get('aprobado')), r.get('caso', '')))
    ) or "<tr><td colspan='6' class='vacio'>Aún no se han corrido evals. Abre un chat y escribe /evals todos</td></tr>"

    filas_ag = "".join(
        f"<li><span class='pill {'chat' if a['tipo']=='chat' else ''}'>{e(a['tipo'])}</span> <b>{e(a['nombre'])}</b><br><small>{e(a['desc'])}</small></li>"
        for a in agentes()
    )
    filas_rotas = "".join(f"<li class='mono'>{e(r)}</li>" for r in rotas) or "<li>Todas las rutas del Feature Map existen.</li>"

    tarjetas = "".join(f"<div class='kpi'><div class='v'>{e(v)}</div><div class='l'>{e(l)}</div></div>" for l, v in kpis)
    generado = dt.datetime.now().strftime("%d/%m/%Y %H:%M")

    PANEL.write_text(f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Control Glass</title>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--tx:#14171c;--mut:#5b6472;--bd:#e3e6ea;--ok:#1a7f4b;--okb:#e3f5ec;--ko:#b42318;--kob:#fde8e6;--wa:#8a5a00;--wab:#fdf1d8;--ac:#2f5bd3;--acb:#e6ecfb}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f1115;--card:#171a20;--tx:#e8eaee;--mut:#9aa3b2;--bd:#2a2f38;--ok:#4cc38a;--okb:#13291f;--ko:#ff7b72;--kob:#331a19;--wa:#e3b341;--wab:#2e2613;--ac:#7aa2ff;--acb:#1a2340}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--tx);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:24px 16px 64px}}h1{{margin:0;font-size:22px}}h2{{font-size:15px;margin:0 0 12px;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}}
.sub{{color:var(--mut);margin:4px 0 20px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-bottom:20px}}
.kpi,.card{{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px 16px}}.kpi .v{{font-size:26px;font-weight:650}}.kpi .l{{color:var(--mut);font-size:13px}}
.card{{margin-bottom:16px;overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}th,td{{text-align:left;padding:8px 6px;border-bottom:1px solid var(--bd);vertical-align:top}}th{{color:var(--mut);font-weight:600}}
.mono{{font-family:ui-monospace,Menlo,monospace;font-size:13px;white-space:nowrap}}.vacio{{color:var(--mut);text-align:center;padding:18px}}
.pill{{display:inline-block;padding:1px 8px;border-radius:99px;font-size:12px;background:var(--acb);color:var(--ac)}}.pill.ok,.pill.completada{{background:var(--okb);color:var(--ok)}}
.pill.fallo,.pill.error,.pill.bloqueada{{background:var(--kob);color:var(--ko)}}.pill.pendiente,.pill.activa,.pill.en_curso{{background:var(--wab);color:var(--wa)}}.pill.chat{{background:var(--okb);color:var(--ok)}}
.dos{{display:grid;grid-template-columns:2fr 1fr;gap:16px}}@media(max-width:820px){{.dos{{grid-template-columns:1fr}}}}ul{{margin:0;padding-left:18px}}li{{margin-bottom:8px}}small{{color:var(--mut)}}
</style></head><body><main>
<h1>Control Glass — Equipo Aurial</h1><p class="sub">Generado {e(generado)} · Regenera con <span class="mono">python3 _Equipo/Control/control.py panel</span></p>
<div class="grid">{tarjetas}</div>
<div class="card"><h2>Misiones</h2><table><tr><th>ID</th><th>Misión</th><th>Responsable</th><th>Estado</th><th>Límite</th></tr>{filas_mis}</table></div>
<div class="card"><h2>Evals (último resultado por caso)</h2><table><tr><th>Caso</th><th>Objetivo</th><th>Nota</th><th>Estado</th><th>Fecha</th><th>Motivo</th></tr>{filas_evals}</table></div>
<div class="dos">
<div class="card"><h2>Actividad reciente</h2><table><tr><th>Cuándo</th><th>Agente</th><th>Tipo</th><th>Qué</th><th>Estado</th></tr>{filas_ev}</table></div>
<div><div class="card"><h2>Agentes</h2><ul>{filas_ag}</ul></div><div class="card"><h2>Salud del Feature Map</h2><ul>{filas_rotas}</ul></div></div>
</div></main></body></html>""", encoding="utf-8")
    print(f"OK panel generado: {PANEL}")


def main():
    p = argparse.ArgumentParser(description="Control Glass del Equipo Aurial")
    sub = p.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("log")
    l.add_argument("--agente", required=True)
    l.add_argument("--tipo", required=True)
    l.add_argument("--resumen", required=True)
    l.add_argument("--estado", default="ok", choices=["ok", "pendiente", "error"])
    l.add_argument("--ref", help="Archivo, misión, issue o hilo relacionado")
    sub.add_parser("panel")
    sub.add_parser("rutas")
    a = p.parse_args()
    {"log": cmd_log, "panel": cmd_panel, "rutas": cmd_rutas}[a.cmd](a)


if __name__ == "__main__":
    main()
