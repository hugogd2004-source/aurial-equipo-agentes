---
description: Diseña la arquitectura de automatización completa para un cliente. Diagnóstico → Arquitectura técnica → Workflow n8n.
argument-hint: Describe el negocio del cliente, sus procesos actuales y qué quieren automatizar
---

# Automatizar Cliente — De Proceso Manual a Sistema Automático

Objetivo: diseñar la solución de automatización completa para un cliente, desde el diagnóstico hasta el workflow técnico listo para implementar.

Input recibido: $ARGUMENTS

---

## FASE 1: Diagnóstico de procesos

Usa el **aurial-audit-agent** para:
1. Mapear los procesos actuales del cliente e identificar los 3 más costosos/ineficientes
2. Priorizar qué automatizar primero por ROI
3. Definir el trigger, input y output de cada proceso a automatizar

Usa el **aurial-audit-roi** para calcular el impacto financiero de la automatización principal.

---

## FASE 2: Arquitectura técnica

Con el diagnóstico, usa el **aurial-tech-agent** para:
1. Diseñar la arquitectura completa del sistema (herramientas, integraciones, flujo)
2. Definir las credenciales y accesos necesarios
3. Estimar el tiempo de implementación y coste mensual de herramientas
4. Identificar posibles puntos de fallo y cómo manejarlos

---

## FASE 3: Workflow n8n

Usa el **aurial-tech-n8n** (sub-agente) para:
1. Diseñar el workflow principal nodo por nodo
2. Documentar la configuración de cada nodo clave
3. Definir el path de test y cómo verificar que funciona
4. Añadir el manejo de errores con notificación

---

## ENTREGA FINAL

1. **Diagnóstico** (procesos + ROI estimado con números)
2. **Arquitectura del sistema** (herramientas + flujo + estimaciones)
3. **Workflow n8n** (nodos + configuración + test path)
4. **Próximos pasos** (qué necesita el cliente para arrancar)
