# Equipo Aurial

Director de Operaciones + Asistente + especialistas, con feedback loop, Control Glass, Feature Map y evals. Corre en Claude Code (app de escritorio), en local.

## Uso diario

| Quiero… | Hago |
|---|---|
| Pedir una tarea de negocio | Sesión nueva en `AURIAL CODE` → `/director <tarea>` |
| Agenda, bandeja, recordatorios | Sesión nueva → `/asistente <petición>` |
| Ver qué ha pasado | `/director estado`, o abrir `_Equipo/Control/panel.html` |
| Probar que los agentes siguen bien | `/evals todos` (o `/evals aurial-vigia-ventas`) |

Consejo: deja fijadas en la barra lateral una sesión "Director" y otra "Asistente" y vuelve siempre a ellas. Lo importante sobrevive igualmente en `_Equipo/Memoria/`.

## Cómo decide el Director

- **Una vez** → lo hace él o un especialista, y te lo entrega.
- **Varios días** → crea una misión en `_Equipo/Misiones/` con responsable; la rutina diaria la avanza y te avisa cuando un paso es tuyo.
- **Recurrente** → escribe la rutina en `_Equipo/Rutinas/` y la programa.

## Rutinas programadas

Corren con la app abierta (si estaba cerrada, al abrirla): ventas atascadas (L–V 08:30), errores de la app (L–V 09:00), misiones (diario 09:30), evals (domingo 20:00).

## Para activar del todo

1. **Ventas**: pon el ID de la hoja Outreach en `config.json → ventas.outreach_sheet_id`. Sin él, el vigía usa solo Gmail.
2. **App de pádel**: `brew install gh` → `gh auth login` → pon `usuario/repo` en `config.json → app_padel.repo_github`. Hasta entonces la rutina se salta sola.
3. **Cursor**: el vigía deja en cada issue un prompt listo para pegar en Cursor. Si conectas Cursor a GitHub, puedes lanzar su agente desde el propio issue.

## Piezas

Todo está indexado en [FEATURE_MAP.md](FEATURE_MAP.md). Reglas: nadie envía ni publica (solo borradores), nadie hace push a main, todo queda registrado.
