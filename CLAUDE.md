# Equipo de agentes — instrucciones del proyecto

Sistema de agentes para Claude Code: un Director que enruta, especialistas con un solo rol, autocorrección contra rúbricas, misiones de varios días, rutinas programadas, evals y un panel de control.

## Reglas
1. **Identidad**: todo output es coherente con `_Contexto/aurial_contexto.txt`. La marca se lee de `_Marca/` en tiempo de ejecución; no se escribe dentro de agentes, skills ni rutinas.
2. **Un rol por agente**. Antes de crear o usar agentes, lee `_Equipo/FEATURE_MAP.md` y actualízalo si cambias algo.
3. **Antes de entregar**: skill `autocorreccion` con la rúbrica de `_Equipo/Calidad/rubricas/`.
4. **Registro**: toda acción con efecto → `python3 _Equipo/Control/control.py log ...`.
5. **Límites**: nadie envía emails ni publica (solo borradores), nadie hace push a main, sin credenciales ni datos de clientes en el código.
