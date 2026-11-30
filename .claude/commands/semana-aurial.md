---
description: Genera el plan de contenido y alertas estratégicas de la semana para Aurial.
argument-hint: Opcional — objetivos o temas específicos para esta semana
---

# Semana Aurial — Contenido + Inteligencia

Objetivo: arrancar la semana con el calendario de contenido LinkedIn listo y las alertas estratégicas que pueden generar oportunidades esta semana.

Input recibido: $ARGUMENTS

---

## FASE 0: Proyectos de la semana pasada

Antes de generar ningún contenido, pregunta al usuario:

> "¿Completaste algún proyecto, entrega o hito esta semana que quieras incluir como material para los posts? (cliente nuevo, automatización entregada, resultado concreto, aprendizaje, etc.)"

Espera la respuesta. Si el usuario proporciona proyectos:
- Extraer el resultado o aprendizaje más concreto y potente de cada uno
- Marcarlos como candidatos prioritarios para posts de tipo **resultado** o **autoridad**
- Usarlos como input real en la Fase 2

Si el usuario no tiene nada o escribe "no" / "ninguno", continuar directamente a la Fase 1.

---

## FASE 1: Inteligencia de la semana

Usa el **aurial-intelligence-agent** para:
1. Identificar 2-3 tendencias o noticias de esta semana relevantes para Aurial (IA, automatización, PYMEs)
2. Detectar si alguna de estas tendencias es una oportunidad de servicio o posicionamiento inmediato
3. Recomendar si hay un nicho o sector especialmente activo esta semana

---

## FASE 2: Calendario de contenido

Con el contexto de la Fase 0 y la Fase 1, usa el **aurial-growth-agent** para:
1. Proponer el calendario de 5 posts para la semana (lunes a viernes)
2. Distribuir: 2 posts de dolor, 1 de resultado, 1 de autoridad, 1 de objeción o tendencia
3. Si hay proyectos reales de la Fase 0, priorizarlos para los slots de resultado o autoridad
4. Para cada post: día, tipo, hook, idea central y CTA
5. Desarrollar completamente los 2 posts de mayor prioridad (listos para publicar)

---

## ENTREGA FINAL

### Alertas estratégicas de la semana
[máx. 3 bullets concisos]

### Calendario semanal
| Día | Tipo | Hook | CTA |
|-----|------|------|-----|
| Lunes | ... | ... | ... |
| Martes | ... | ... | ... |
| Miércoles | ... | ... | ... |
| Jueves | ... | ... | ... |
| Viernes | ... | ... | ... |

### Posts desarrollados (2 completos, listos para publicar)
[Post 1]
[Post 2]
