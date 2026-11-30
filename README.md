# Equipo de agentes para Claude Code

Un **Director de Operaciones** que recibe tareas en lenguaje natural, decide quién las hace y responde de la calidad final. Detrás, 17 especialistas con un solo rol cada uno, un bucle de autocorrección, misiones de varios días, rutinas programadas, evals y un panel de control.

Corre en local con [Claude Code](https://claude.com/claude-code). Sin servidores ni dependencias externas (Python 3 estándar).

## Cómo funciona

```
Tú ──> /director <tarea>
          │  clasifica
          ├─ A. Una vez, sencilla ........ la hace él
          ├─ B. Una vez, especializada ... delega a UN especialista con brief completo
          │                                (si cruza dominios, encadena: la salida de uno es la entrada del siguiente)
          ├─ C. Varios días .............. crea una misión con responsable y plan; una rutina diaria la avanza
          └─ D. Recurrente ............... escribe la rutina y la programa
          │
          ├─ contrasta con metas.md (¿esto mueve la métrica maestra?)
          ├─ autocorrección: borrador → crítica contra rúbrica con evidencia → corrección (hasta nota ≥ 8)
          └─ registra la acción en el Control Glass
```

## Piezas

| Pieza | Dónde |
|---|---|
| Chats: `/director`, `/asistente`, `/evals` | `.claude/commands/` |
| 17 especialistas (ventas, contenido, datos, n8n, proformas…) | `.claude/agents/` |
| Skills `autocorreccion`, `mision`, `post-writer` y `voice-builder` (estas dos de [charlie947/social-media-skills](https://github.com/charlie947/social-media-skills), MIT, adaptadas) | `.claude/skills/` |
| Mapa de todo lo que existe (si no está aquí, no existe) | `_Equipo/FEATURE_MAP.md` |
| Rúbricas de calidad, una por tipo de salida | `_Equipo/Calidad/rubricas/` |
| Rutinas programadas | `_Equipo/Rutinas/` |
| Misiones de varios días | `_Equipo/Misiones/` |
| Panel y registro (Control Glass) | `_Equipo/Control/` |
| Evals: casos, datos ficticios y checks deterministas | `_Equipo/Evals/` |

## Empezar

1. Clona el repo y ábrelo en Claude Code.
2. Rellena tu contexto: `_Contexto/aurial_contexto.txt`, `_Marca/aurial_marca.txt` y `_Conocimiento/Perfil/metas.md`.
3. Opcional: IDs de tus fuentes en `_Equipo/config.json` (vacío = el agente avisa y sigue con lo que tenga).
4. Sesión nueva → `/director <tu tarea>`.

```bash
python3 _Equipo/Evals/checks.py estructura   # comprueba que el mapa y los archivos cuadran
python3 _Equipo/Control/control.py panel     # genera _Equipo/Control/panel.html
```

El registro, la misión y los resultados de evals que trae el repo son **datos de ejemplo ficticios** para ver el panel con contenido. Bórralos al empezar.

## Límites (para todos los agentes)

- Nunca envían emails ni publican: dejan borradores y avisan.
- Nunca hacen push a la rama principal ni merge.
- Sin credenciales ni datos de clientes dentro de agentes, skills o rutinas: se leen de su fuente en cada ejecución.
- Todo queda registrado.
