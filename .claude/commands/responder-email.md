---
description: Clasifica y responde cualquier email o mensaje entrante con tono Aurial.
argument-hint: Pega el email o mensaje que has recibido
---

# Responder Email — Gestión de Comunicación

Objetivo: clasificar el mensaje entrante, priorizar y generar la respuesta lista para enviar.

Input recibido: $ARGUMENTS

---

## PROCESO

Usa el **aurial-ops-agent** para:
1. Clasificar el mensaje (tipo + prioridad)
2. Determinar la acción recomendada
3. Redactar la respuesta con tono Aurial

Si el mensaje es de un lead interesado (clasificación: Lead caliente o tibio), después de la respuesta del Ops Agent usa el **aurial-sales-qualifier** para evaluar el AURIAL SCORE del remitente con la información disponible y añadirlo al output.

---

## ENTREGA FINAL

```
CLASIFICACIÓN: [tipo]
PRIORIDAD: [Alta / Media / Baja / Ignorar]

RESPUESTA:
Asunto: [si aplica]
---
[texto del email listo para enviar]
---

[Si es lead] AURIAL SCORE: X/5 → Recomendación de siguiente paso
```
