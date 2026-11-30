# Issue #14 — No deja reservar la pista justo cuando acaba la anterior

**Etiquetas**: bug
**Reportado por**: club de prueba (ficticio)

Si la pista 2 tiene una reserva de 17:30 a 19:00, al intentar reservar la pista 2 a las 19:00 del mismo día sale "PISTA_OCUPADA". A las 19:30 sí deja. Nos está haciendo perder la franja de 19:00, que es la más demandada.

**Pasos**
1. Reserva existente: pista 2, 2026-11-20, inicio 17:30 (90 min).
2. Nueva reserva: pista 2, 2026-11-20, inicio 19:00.
3. Resultado: error PISTA_OCUPADA. Esperado: reserva creada.

**Log**
```
Error: PISTA_OCUPADA
    at crearReserva (src/reservas.js:25:11)
```
