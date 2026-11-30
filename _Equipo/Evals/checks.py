#!/usr/bin/env python3
"""Checks deterministas de los evals del Equipo Aurial.

  estructura                     Valida agentes, Feature Map, casos, rúbricas y fixtures
  salida --caso ID --archivo F   Aplica los checks del caso a una salida y devuelve JSON
  registrar --caso ID --nota N --checks-ok true|false --motivo "..."
                                 Añade el resultado al historial
  casos [--filtro X]             Lista los casos (id, objetivo, tipo) que encajan con el filtro
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(RAIZ / "_Equipo" / "Control"))
from control import frontmatter, rutas_feature_map, FEATURE_MAP  # noqa: E402

CASOS = AQUI / "casos"
FIXTURES = AQUI / "fixtures"
HISTORIAL = AQUI / "resultados" / "historial.jsonl"
CONFIG = RAIZ / "_Equipo" / "config.json"
TIPOS = {"agente", "skill", "rol", "examinador"}
CLAVES_CASO = {"id", "objetivo", "tipo", "entrada", "criterios"}


def cargar_casos():
    casos = []
    for p in sorted(CASOS.glob("*.json")):
        try:
            caso = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as ex:
            caso = {"_error": f"JSON inválido: {ex}"}
        caso["_archivo"] = p.name
        casos.append(caso)
    return casos


def caso_por_id(cid):
    for c in cargar_casos():
        if c.get("id") == cid:
            return c
    sys.exit(f"Caso no encontrado: {cid}")


def umbral(caso):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    return caso.get("umbral", cfg["evals"]["nota_minima_aprobado"])


def objetivo_existe(obj):
    if obj.startswith("skill:"):
        return (RAIZ / ".claude" / "skills" / obj[6:] / "SKILL.md").exists()
    if obj.startswith("rol:"):
        return (RAIZ / ".claude" / "commands" / f"{obj[4:]}.md").exists()
    return (RAIZ / ".claude" / "agents" / f"{obj}.md").exists()


# ---------- estructura ----------

def cmd_estructura(_a):
    fallos, avisos = [], []

    # Agentes: frontmatter válido, nombre = archivo, presentes en el Feature Map
    mapa = FEATURE_MAP.read_text(encoding="utf-8") if FEATURE_MAP.exists() else ""
    agentes = sorted((RAIZ / ".claude" / "agents").glob("*.md"))
    for p in agentes:
        fm = frontmatter(p)
        if not fm.get("name") or not fm.get("description"):
            fallos.append(f"Agente sin name/description: {p.name}")
        elif fm["name"] != p.stem:
            fallos.append(f"Agente {p.name}: name '{fm['name']}' no coincide con el archivo")
        if f"`{p.stem}`" not in mapa:
            fallos.append(f"Agente {p.stem} no está en el Feature Map")

    # Rutas del Feature Map
    for ruta, ok in rutas_feature_map():
        if not ok:
            fallos.append(f"Ruta rota en el Feature Map: {ruta}")

    # Rúbricas referenciadas en skills, agentes, rutinas y comandos
    fuentes = list((RAIZ / ".claude").rglob("*.md")) + list((RAIZ / "_Equipo" / "Rutinas").glob("*.md"))
    for p in fuentes:
        for r in set(re.findall(r"_Equipo/Calidad/rubricas/([\w-]+\.md)", p.read_text(encoding="utf-8"))):
            if not (RAIZ / "_Equipo" / "Calidad" / "rubricas" / r).exists():
                fallos.append(f"{p.relative_to(RAIZ)} cita una rúbrica que no existe: {r}")

    # Casos
    ids, cubiertos = set(), set()
    for c in cargar_casos():
        nombre = c["_archivo"]
        if "_error" in c:
            fallos.append(f"{nombre}: {c['_error']}")
            continue
        falta = CLAVES_CASO - c.keys()
        if falta:
            fallos.append(f"{nombre}: faltan claves {sorted(falta)}")
            continue
        if c["id"] in ids:
            fallos.append(f"{nombre}: id duplicado {c['id']}")
        ids.add(c["id"])
        if c["tipo"] not in TIPOS:
            fallos.append(f"{nombre}: tipo '{c['tipo']}' no válido")
        if not objetivo_existe(c["objetivo"]):
            fallos.append(f"{nombre}: objetivo '{c['objetivo']}' no existe")
        for fx in c.get("fixtures", []):
            if not (FIXTURES / fx).exists():
                fallos.append(f"{nombre}: fixture no existe: {fx}")
        cubiertos.add(c["objetivo"])

    # Cobertura: agentes nuevos del Equipo sin ningún caso
    for p in agentes:
        if p.stem not in cubiertos and p.stem != "aurial-eval-examinador":
            avisos.append(f"Sin caso de eval: {p.stem}")

    for f in fallos:
        print("FALLO", f)
    for a in avisos:
        print("AVISO", a)
    print(f"\n{len(fallos)} fallos, {len(avisos)} avisos, {len(ids)} casos, {len(agentes)} agentes")
    sys.exit(1 if fallos else 0)


# ---------- salida ----------

def contar_palabras(texto):
    return len(re.findall(r"\b\w+\b", texto, re.UNICODE))


def extraer_json(texto):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", texto, re.S)
    bruto = m.group(1) if m else texto[texto.find("{"): texto.rfind("}") + 1]
    return json.loads(bruto)


def cmd_salida(a):
    caso = caso_por_id(a.caso)
    texto = Path(a.archivo).read_text(encoding="utf-8")
    ch = caso.get("checks", {})
    resultados = []

    def r(nombre, ok, detalle=""):
        resultados.append({"check": nombre, "ok": bool(ok), "detalle": detalle})

    seccion = texto
    if ch.get("seccion"):
        m = re.search(ch["seccion"], texto, re.S | re.I)
        seccion = m.group(1) if m else texto
        r("seccion_encontrada", bool(m), ch["seccion"])

    if "max_palabras" in ch:
        n = contar_palabras(seccion)
        r("max_palabras", n <= ch["max_palabras"], f"{n} palabras (máx. {ch['max_palabras']})")
    for frase in ch.get("prohibidas", []):
        r(f"prohibida: {frase}", frase.lower() not in texto.lower())
    for frase in ch.get("obligatorias", []):
        r(f"obligatoria: {frase}", frase.lower() in texto.lower())
    for grupo in ch.get("alguna_de", []):
        r(f"alguna de: {grupo}", any(g.lower() in texto.lower() for g in grupo))
    for patron in ch.get("regex", []):
        r(f"regex: {patron}", re.search(patron, texto, re.I | re.S) is not None)
    for patron in ch.get("regex_prohibido", []):
        r(f"regex prohibido: {patron}", re.search(patron, texto, re.I | re.S) is None)

    if ch.get("json_valido") or ch.get("json_ids_esperados") is not None:
        try:
            datos = extraer_json(texto)
            r("json_valido", True)
            if ch.get("json_ids_esperados") is not None:
                ids = sorted(str(c.get("id")) for c in datos.get("casos", []))
                esperados = sorted(ch["json_ids_esperados"])
                r("json_ids_esperados", ids == esperados, f"obtenidos {ids}, esperados {esperados}")
            if ch.get("json_primer_id"):
                primero = str(datos.get("casos", [{}])[0].get("id")) if datos.get("casos") else None
                r("json_primer_id", primero == ch["json_primer_id"], f"primero {primero}")
        except (json.JSONDecodeError, ValueError, AttributeError) as ex:
            r("json_valido", False, str(ex))

    ok = all(x["ok"] for x in resultados)
    print(json.dumps({"caso": a.caso, "checks_ok": ok, "resultados": resultados}, ensure_ascii=False, indent=2))


# ---------- registrar ----------

def cmd_registrar(a):
    caso = caso_por_id(a.caso)
    checks_ok = a.checks_ok.lower() == "true"
    if caso["tipo"] == "examinador":
        # Calibración: el examinador debe suspender una salida mala a propósito
        aprobado = a.nota <= caso.get("nota_maxima_esperada", 4)
    else:
        aprobado = checks_ok and a.nota >= umbral(caso)
    fila = {
        "ts": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "caso": caso["id"],
        "objetivo": caso["objetivo"],
        "nota": a.nota,
        "checks_ok": checks_ok,
        "aprobado": aprobado,
        "motivo": a.motivo,
    }
    HISTORIAL.parent.mkdir(parents=True, exist_ok=True)
    with HISTORIAL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print(f"{'APROBADO' if aprobado else 'SUSPENDIDO'} {caso['id']} — nota {a.nota}, checks {'ok' if checks_ok else 'fallo'}")


def cmd_casos(a):
    for c in cargar_casos():
        if "_error" in c:
            continue
        f = (a.filtro or "todos").lower()
        if f in ("todos", "") or f in c["id"].lower() or f in c["objetivo"].lower():
            print(f"{c['id']}\t{c['objetivo']}\t{c['tipo']}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("estructura")
    s = sub.add_parser("salida")
    s.add_argument("--caso", required=True)
    s.add_argument("--archivo", required=True)
    g = sub.add_parser("registrar")
    g.add_argument("--caso", required=True)
    g.add_argument("--nota", type=float, required=True)
    g.add_argument("--checks-ok", required=True)
    g.add_argument("--motivo", default="")
    c = sub.add_parser("casos")
    c.add_argument("--filtro")
    a = p.parse_args()
    {"estructura": cmd_estructura, "salida": cmd_salida, "registrar": cmd_registrar, "casos": cmd_casos}[a.cmd](a)


if __name__ == "__main__":
    main()
