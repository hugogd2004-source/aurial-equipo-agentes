# FEATURE MAP — Equipo Aurial

Mapa de qué existe, dónde vive y cómo se usa. **Todo agente lo lee antes de actuar.** Si algo no está aquí, no existe para el sistema: añádelo al crearlo.

`checks.py estructura` valida que cada ruta de este archivo existe. Una ruta rota = eval suspendida.

---

## 1. Puntos de entrada (chats)

| Chat | Cómo se abre | Rol | Ruta |
|---|---|---|---|
| Director de Operaciones | Sesión nueva → `/director` | Recibe tareas de negocio, ejecuta o delega, crea misiones y rutinas | `.claude/commands/director.md` |
| Asistente | Sesión nueva → `/asistente` | Agenda, bandeja, recordatorios y recados del fundador | `.claude/commands/asistente.md` |
| Coordinador de evals | `/evals [agente\|todos]` | Ejecuta las pruebas y pide nota al examinador | `.claude/commands/evals.md` |

Solo los chats (hilo principal) pueden lanzar subagentes. Un subagente nunca lanza otro.

---

## 2. Subagentes especialistas

Rol único por agente. Si dos encajan, gana el de la columna "Cuándo".

| Agente | Cuándo | Entrega | Ruta |
|---|---|---|---|
| `aurial-growth-agent` | Contenido de **LinkedIn** | Post / calendario / hooks | `.claude/agents/aurial-growth-agent.md` |
| `aurial-instagram-agent` | Contenido de **Instagram** (post, carrusel, reel, stories) | Pieza con copy + guion visual | `.claude/agents/aurial-instagram-agent.md` |
| `aurial-data-analyst` | Analizar datos (CSV, Sheets, métricas, embudo) | Hallazgos + números + siguiente acción | `.claude/agents/aurial-data-analyst.md` |
| `aurial-padel-expert` | Mercado de pádel en España: clubes, federaciones, competencia, tendencias | Informe con fuentes | `.claude/agents/aurial-padel-expert.md` |
| `aurial-vigia-ventas` | Detectar ventas/procesos atascados | Lista priorizada con contexto por caso | `.claude/agents/aurial-vigia-ventas.md` |
| `aurial-vigia-errores` | Analizar errores reportados de la app de pádel | Diagnóstico + causa + fix propuesto | `.claude/agents/aurial-vigia-errores.md` |
| `aurial-ops-agent` | Redactar emails y mensajes | Email listo (asunto + cuerpo) | `.claude/agents/aurial-ops-agent.md` |
| `aurial-sales-agent` | Estrategia de cierre de un lead concreto | Diagnóstico + mensaje de cierre | `.claude/agents/aurial-sales-agent.md` |
| `aurial-sales-qualifier` | Puntuar un lead rápido | AURIAL SCORE | `.claude/agents/aurial-sales-qualifier.md` |
| `aurial-copy-agent` | Landings, propuestas, ofertas | Copy de conversión | `.claude/agents/aurial-copy-agent.md` |
| `aurial-proforma-agent` | **Factura proforma** con importes (no propuesta persuasiva, no factura definitiva) | PDF + HTML + JSON en `Aurial/Proformas/` (una carpeta por año) | `.claude/agents/aurial-proforma-agent.md` |
| `aurial-audit-agent` | Diagnóstico de procesos de un cliente | Informe de ineficiencias | `.claude/agents/aurial-audit-agent.md` |
| `aurial-audit-roi` | Calcular ROI de una automatización | Ahorro, payback, ROI año 1 | `.claude/agents/aurial-audit-roi.md` |
| `aurial-tech-agent` | Arquitectura de automatización | Diseño técnico | `.claude/agents/aurial-tech-agent.md` |
| `aurial-tech-n8n` | Workflow n8n concreto | Nodos + configuración | `.claude/agents/aurial-tech-n8n.md` |
| `aurial-intelligence-agent` | Oportunidades de mercado de Aurial | Análisis estratégico | `.claude/agents/aurial-intelligence-agent.md` |
| `aurial-eval-examinador` | **Solo evals.** Puntuar una salida contra criterios | Nota 0–10 + motivos | `.claude/agents/aurial-eval-examinador.md` |

Nuevo especialista → plantilla `_Equipo/Plantillas/agente.md`, fila en esta tabla y un caso en `_Equipo/Evals/casos/`.

---

## 3. Skills

| Skill | Qué hace | Quién la usa | Ruta |
|---|---|---|---|
| `autocorreccion` | Feedback loop: borrador → crítica contra rúbrica → revisión, antes de entregar | Todos, siempre antes de entregar | `.claude/skills/autocorreccion/SKILL.md` |
| `mision` | Convierte una tarea de varios días en misión con responsable, plan y seguimiento | Director | `.claude/skills/mision/SKILL.md` |
| `consejero` | Decisiones, priorización, contraste con metas | Director (decisiones no triviales) | plugin `consejero` |
| `post-writer` | Redacta posts de LinkedIn con la voz del fundador: enfoque, estructura, borrador, autocorrección. Externa (charlie947/social-media-skills, MIT), adaptada | `aurial-growth-agent` | `.claude/skills/post-writer/SKILL.md` |
| `voice-builder` | Crea o rehace `_Marca/about-me.md` y `_Marca/voice.md` con una entrevista y 3–5 posts reales. Externa (misma fuente), adaptada | Director / `aurial-growth-agent` | `.claude/skills/voice-builder/SKILL.md` |
| `lemo-opuscar` | Vídeos hechos con código (render fotograma a fotograma, música y efectos) para demos de producto | Director | plugin externo `lemo-opuscar` (opcional) |

Rúbricas del feedback loop: `_Equipo/Calidad/rubricas/` (una por tipo de salida; `general.md` si no hay específica).

---

## 4. Rutinas (tareas programadas)

Cada rutina es un archivo con el procedimiento. La tarea programada solo dice "ejecuta esta rutina". Corren con la app de escritorio abierta; si estaba cerrada, se ejecutan al abrirla.

| Rutina | Cuándo | Qué hace | Ruta |
|---|---|---|---|
| Ventas atascadas — **PAUSADA desde 2026-11-18** | (L–V 08:30) | Vigía detecta → Ops redacta → borradores en Gmail | `_Equipo/Rutinas/ventas-atascadas.md` |
| Errores app pádel | L–V 09:00 | Vigía diagnostica issues nuevos → comenta fix en GitHub | `_Equipo/Rutinas/errores-app.md` |
| Revisión de misiones | Diario 09:30 | Avanza un paso cada misión activa | `_Equipo/Rutinas/revision-misiones.md` |
| Evals semanales | Domingo 20:00 | Corre `/evals todos` y avisa de regresiones | `_Equipo/Rutinas/evals-semanales.md` |

---

## 5. Control Glass (visibilidad)

| Pieza | Qué es | Cómo se usa | Ruta |
|---|---|---|---|
| Registro | Log append-only de cada acción de cada agente | `python3 _Equipo/Control/control.py log --agente X --tipo Y --resumen "..."` | `_Equipo/Control/control.py` |
| Panel | HTML con agentes, misiones, actividad, evals y salud del mapa | `python3 _Equipo/Control/control.py panel` → abre `_Equipo/Control/panel.html` | `_Equipo/Control/control.py` |
| Memoria del Director | Pendientes, decisiones y contexto entre chats | Leer al empezar, actualizar al cerrar | `_Equipo/Memoria/director.md` |
| Memoria del Asistente | Preferencias y recados abiertos del fundador | Leer al empezar, actualizar al cerrar | `_Equipo/Memoria/asistente.md` |
| Misiones | Una ficha por tarea de varios días | Skill `mision` | `_Equipo/Misiones/` |

Tipos de evento de registro: `tarea`, `delegacion`, `mision`, `rutina`, `borrador`, `autocorreccion`, `eval`, `error`.

---

## 6. Evals

| Pieza | Ruta |
|---|---|
| Coordinador | `.claude/commands/evals.md` |
| Casos de prueba | `_Equipo/Evals/casos/` |
| Datos de prueba (ficticios) | `_Equipo/Evals/fixtures/` |
| Examinador | `.claude/agents/aurial-eval-examinador.md` |
| Checks deterministas | `_Equipo/Evals/checks.py` |
| Historial de resultados | `_Equipo/Evals/resultados/` |

---

## 7. Fuentes de datos y herramientas

| Fuente | Acceso | Puntero |
|---|---|---|
| Contexto de empresa | Lectura | `_Contexto/aurial_contexto.txt` |
| Marca (tono, claims) | Lectura en tiempo de ejecución | `_Marca/aurial_marca.txt` |
| Voz y perfil para contenido (provisional hasta tener posts reales) | Lectura; escritura solo con `voice-builder` | `_Marca/voice.md` · `_Marca/about-me.md` |
| Metas y lo que NO se hace | Lectura | `_Conocimiento/Perfil/metas.md` |
| Umbrales y punteros | Lectura | `_Equipo/config.json` |
| Conocimiento verificado de pádel | Lectura y escritura (`aurial-padel-expert`) | `_Equipo/Conocimiento/padel.md` |
| Datos fiscales del emisor (Aurial) | Lectura; `aurial-proforma-agent` rellena los PENDIENTE | `_Equipo/Datos/emisores/aurial.json` |
| Generador de proformas | `python3 _Equipo/Herramientas/proforma/generar.py <datos.json> [--check]`. Si el emisor tiene `"estilo": "factura_n8n"`, usa el diseño de las facturas n8n; con `carpeta_salida`, numera en esa carpeta | `_Equipo/Herramientas/proforma/generar.py` |
| Plantilla de datos de proforma | Se copia por cada proforma | `_Equipo/Herramientas/proforma/plantilla_datos.json` |
| Hoja Outreach (pipeline cold email) | Conector Google Drive | `config.json → ventas.outreach_sheet_id` |
| Gmail | Conector Gmail. **Solo leer y crear borradores. Nunca enviar.** | — |
| Google Calendar | Conector Calendar | — |
| GitHub (app pádel) | CLI `gh` (instalar: `brew install gh` + `gh auth login`) | `config.json → app_padel.repo_github` |
| Cursor | Handoff: el vigía deja en el issue un prompt listo para Cursor | `config.json → app_padel.handoff_cursor` |
| n8n | MCP `n8n-mcp` | `Aurial/N8N WORKFLOWS/` |
| Tareas programadas | Conector `scheduled-tasks` | — |

---

## 8. Límites (todos los agentes)

1. **Nunca enviar** emails, mensajes ni publicar. Se dejan borradores; el fundador envía.
2. **Nunca** push a la rama principal ni merge. Como mucho, comentario en issue o PR en borrador si `permitir_pr_borrador` es `true`.
3. Sin datos de clientes ni credenciales dentro de agentes, skills o rutinas. Los datos se leen de su fuente en cada ejecución.
4. Antes de borrar o sobrescribir algo, mirarlo. Ante algo irreversible, preguntar.
5. Todo lo que se hace se registra en el Control Glass.
