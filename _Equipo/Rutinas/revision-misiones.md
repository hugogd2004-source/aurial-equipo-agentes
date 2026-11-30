# Rutina: revisión de misiones

**Ejecuta**: Director (hilo principal). **Cuándo**: diario 09:30.
**Resultado**: cada misión activa avanza un paso o queda marcada como bloqueada, con resumen.

## Pasos

1. Lista `_Equipo/Misiones/M-*.md`. Si no hay ninguna `activa` → registra `--tipo rutina --resumen "Misiones: ninguna activa"` y termina con "Sin misiones activas."
2. Para cada misión activa, sigue la skill `mision` → sección **2. Avanzar una misión**.
3. Misión con `ultima_revision` de hace más de 7 días y sin pasos nuevos → `estado: bloqueada`, motivo "sin avance en 7 días".
4. Pasos que esperan al fundador → recógelos todos en el resumen; son lo más importante.
5. Regenera el panel: `python3 _Equipo/Control/control.py panel`.
6. Registra `--tipo rutina --resumen "Misiones: N avanzadas, M esperando al fundador, K bloqueadas"`.
7. **Resumen final**:
   ```
   Misiones — <fecha>
   Te esperan: • <misión> — <paso>
   Avanzadas: • <misión> — <paso hecho>
   Bloqueadas: • <misión> — <motivo>
   ```
