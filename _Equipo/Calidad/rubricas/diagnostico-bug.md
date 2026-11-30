# Rúbrica: diagnóstico de bug

| # | Criterio | Puntos |
|---|---|---|
| B1 | **[BLOQUEANTE]** La causa raíz apunta a un fichero y línea concretos que existen en el código leído (o la confianza está marcada `baja` y dice qué falta) | — |
| B2 | **[BLOQUEANTE]** El fix es mínimo: solo toca lo necesario para el bug, sin refactors | — |
| B3 | Explica el mecanismo: por qué el código produce exactamente el síntoma reportado | 2 |
| B4 | Verificación concreta: test o pasos reproducibles | 2 |
| B5 | Severidad coherente con el impacto (reservas, pagos o pérdida de datos = crítica) | 1 |
| B6 | Riesgos del fix identificados (qué más podría romperse) | 1 |
| B7 | Prompt para Cursor autocontenido: se entiende sin leer el issue | 2 |
| B8 | No incluye secretos, tokens ni datos personales del log | 1 |
