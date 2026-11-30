---
description: Qualifica un lead y genera la estrategia + mensajes exactos para cerrarlo.
argument-hint: Pega la conversación o describe la situación con el lead
---

# Cerrar Lead — Del Interés al Sí

Objetivo: analizar la situación con un lead y generar la estrategia y mensajes exactos para convertirlo en cliente.

Input recibido: $ARGUMENTS

---

## FASE 1: Calificación rápida

Usa el **aurial-sales-qualifier** (sub-agente) para:
1. Calcular el AURIAL SCORE del lead
2. Identificar las dimensiones fuertes y débiles
3. Recomendar si proceder, nutrir o descartar

Si el score es 0-1 → entregar solo un mensaje de nurturing automatizado y parar.

---

## FASE 2: Estrategia de cierre

Si el score es ≥ 2, usa el **aurial-sales-agent** para:
1. Identificar las 2-3 objeciones más probables según el perfil
2. Diseñar la secuencia de conversación ideal (máx. 3 pasos)
3. Generar los mensajes exactos para cada paso

---

## FASE 3: Material de apoyo (si necesario)

Si el lead necesita prueba o más contexto, usa el **aurial-copy-agent** para:
1. Adaptar el pitch del servicio relevante al problema específico del lead
2. Generar una mini-propuesta de valor personalizada (máx. 5 líneas)

---

## ENTREGA FINAL

```
AURIAL SCORE: X/5 → [ESTADO]

ESTRATEGIA:
[descripción en 2-3 líneas]

MENSAJE 1 (enviar hoy):
[texto listo para copiar]

MENSAJE 2 (si no responde en 48h):
[texto listo para copiar]

MENSAJE 3 (cierre o pausa):
[texto listo para copiar]

MATERIAL DE APOYO:
[si aplica]
```
