---
description: Pipeline completo para convertir un prospecto en cliente. Diagnóstico → Propuesta → Estrategia de cierre.
argument-hint: Describe brevemente el negocio del prospecto y lo que sabes de él
---

# Nuevo Cliente — Pipeline Completo

Objetivo: transformar la información de un prospecto en un plan de acción completo con diagnóstico, propuesta de valor y estrategia de cierre lista para usar.

Input recibido: $ARGUMENTS

---

## FASE 1: Diagnóstico del negocio

Usa el **aurial-audit-agent** para:
1. Identificar los 3 principales procesos ineficientes del negocio descrito
2. Estimar el impacto económico de cada ineficiencia
3. Priorizar qué automatizar primero por ROI

Usa el **aurial-audit-roi** para cuantificar el impacto de la ineficiencia principal.

---

## FASE 2: Propuesta de valor

Con el diagnóstico anterior, usa el **aurial-copy-agent** para:
1. Construir una propuesta comercial con estructura AURIAL OFFER STRUCTURE
2. Convertir los números del ROI en argumentos de venta irresistibles
3. Redactar el email de envío de propuesta (máx. 100 palabras)

---

## FASE 3: Estrategia de cierre

Usa el **aurial-sales-agent** para:
1. Evaluar el AURIAL SCORE del prospecto con la info disponible
2. Identificar las 2-3 objeciones más probables de este perfil
3. Generar los mensajes exactos de seguimiento post-propuesta

---

## ENTREGA FINAL

Presenta todo en este orden:
1. **Diagnóstico** (problemas + ROI estimado)
2. **Propuesta** (texto listo para enviar)
3. **Email de envío** (listo para copiar)
4. **Estrategia de cierre** (AURIAL SCORE + objeciones + mensajes)
