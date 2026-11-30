---
name: mision
description: "Convierte una tarea de varios días en una misión con responsable, plan por pasos, criterio de hecho y seguimiento diario. Úsala desde el Director cuando una petición no cabe en una sesión, depende de esperar respuestas, o necesita trabajo repartido en el tiempo. También para avanzar, bloquear o cerrar misiones existentes."
---

# Skill: misión

Una misión es una tarea de varios días con **un responsable** (subagente especialista) y una **ficha** que guarda todo su estado. La ficha es la memoria: cada ejecución empieza leyéndola y termina actualizándola.

## 1. Crear una misión

1. **Id**: `M-AAAAMMDD-slug` (fecha de hoy, slug de 2–4 palabras).
2. **Responsable**: elige el especialista del Feature Map (`_Equipo/FEATURE_MAP.md`, sección 2) cuyo "Cuándo" encaja.
   - Si ninguno encaja → crea uno nuevo (paso 4).
   - Si encajan dos → la misión está mal cortada: divídela en dos misiones.
3. **Ficha**: copia `_Equipo/Misiones/_plantilla.md` a `_Equipo/Misiones/<id>.md` y rellena:
   - Objetivo en una frase medible.
   - Criterio de hecho: qué tiene que existir o pasar para cerrarla.
   - Plan: 3–8 pasos, cada uno ejecutable en una sola sesión, con quién lo hace (responsable o el fundador).
   - Fecha límite real (contrasta con las horas reales disponibles del fundador; si no cabe, dilo).
4. **Especialista nuevo** (solo si no existe):
   - Copia `_Equipo/Plantillas/agente.md` a `.claude/agents/aurial-<rol>.md` y rellénalo. Rol único: comprueba que su "Cuándo" no se solapa con ninguna fila del Feature Map.
   - Añade su fila al Feature Map (sección 2).
   - Crea al menos un caso en `_Equipo/Evals/casos/` para él.
   - Avisa al fundador: los agentes nuevos se cargan al abrir una sesión nueva; en esta sesión ejecuta sus pasos con `general-purpose` pasándole el contenido del archivo como instrucciones.
5. **Primer paso**: ejecútalo ya si se puede. No dejes una misión creada sin haber avanzado nada.
6. **Registra**: `python3 _Equipo/Control/control.py log --agente director --tipo mision --resumen "Creada <id>: <objetivo>" --ref _Equipo/Misiones/<id>.md`.

## 2. Avanzar una misión (lo hace la rutina diaria o el Director a petición)

1. Lee la ficha. Si `estado` no es `activa`, salta.
2. Toma el primer paso sin marcar del plan.
   - Si es del **fundador** y no está hecho → no avances; deja el aviso en la bitácora y en el resumen de la rutina.
   - Si es del **responsable** → lanza el subagente con un brief: objetivo de la misión, paso concreto, bitácora previa, formato de entrega.
3. Aplica `autocorreccion` a lo que devuelva.
4. Guarda el entregable en `_Equipo/Misiones/<id>/` (crea la carpeta si no existe) y enlázalo en la bitácora.
5. Marca el paso `[x]`, añade una línea a la bitácora con fecha, y actualiza `ultima_revision`.
6. Si el criterio de hecho se cumple → `estado: completada`. Si un paso falla dos veces seguidas → `estado: bloqueada` con el motivo.
7. Registra en el Control Glass (`--tipo mision`).

## 3. Reglas

- Una ficha, una verdad: nada de estado de la misión fuera de su archivo.
- Las misiones **no envían** nada al exterior. Si un paso implica enviar, el entregable es un borrador y el paso siguiente es del fundador.
- Máximo 5 misiones activas a la vez. Para abrir la sexta, cierra o pausa otra y dilo.
- Misión sin avance en 7 días → la rutina la marca `bloqueada` y lo avisa.
