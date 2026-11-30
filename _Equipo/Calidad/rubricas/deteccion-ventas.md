# Rúbrica: detección de ventas atascadas

| # | Criterio | Puntos |
|---|---|---|
| V1 | **[BLOQUEANTE]** Ningún caso incumple las exclusiones (opt_out, no_reply, descartado, petición de no contacto, automáticos) | — |
| V2 | **[BLOQUEANTE]** Los días parados están bien calculados contra la fecha de hoy y superan el umbral de su tipo | — |
| V3 | Tipo bien asignado según quién escribió el último mensaje | 2 |
| V4 | Orden de prioridad correcto (tipo → señal de compra → días) | 2 |
| V5 | `objetivo_intervencion` es una acción concreta (p. ej. "proponer llamada de 15 min el jueves"), no "hacer seguimiento" | 2 |
| V6 | `senales` cita lo que dijo el contacto, no interpretaciones vagas | 1 |
| V7 | Fuentes con error o sin configurar reportadas en `fuentes` | 1 |
