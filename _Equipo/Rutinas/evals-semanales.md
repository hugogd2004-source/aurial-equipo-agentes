# Rutina: evals semanales

**Ejecuta**: Coordinador de evals (hilo principal). **Cuándo**: domingo 20:00.
**Resultado**: informe de la semana y aviso de regresiones.

## Pasos

1. Abre `.claude/commands/evals.md`, adopta el rol de coordinador y ejecútalo con el argumento `todos`.
2. Compara con la ejecución anterior en `_Equipo/Evals/resultados/historial.jsonl`: regresión = caso que estaba aprobado y ahora suspende, o baja ≥ 2 puntos.
3. **Resumen final**:
   ```
   Evals — <fecha>: X/Y aprobados, media N
   Regresiones: • <caso> <nota antes> → <nota ahora>: <motivo>
   Suspendidos: • <caso>: <motivo>
   Informe: _Equipo/Evals/resultados/<fecha>.md
   ```
4. Si hay regresiones, deja en `_Equipo/Memoria/director.md → Bandeja de entrada` una línea por agente afectado para que el Director lo revise.
