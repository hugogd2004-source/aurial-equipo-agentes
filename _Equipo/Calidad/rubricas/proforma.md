# Rúbrica: factura proforma

| # | Criterio | Puntos |
|---|---|---|
| P1 | **[BLOQUEANTE]** Los importes los ha calculado `generar.py` y un total de línea y el total final se han recalculado aparte con el mismo resultado | — |
| P2 | **[BLOQUEANTE]** Ningún dato inventado: emisor, cliente y precios vienen del fundador o de un archivo; nada queda `PENDIENTE` | — |
| P3 | **[BLOQUEANTE]** La retención de IRPF está decidida explícitamente (tipo del emisor y cliente empresa o autónomo, o 0 si es particular) | — |
| P4 | Pone "FACTURA PROFORMA", tiene numeración `PF-AAAA-NNN` propia y el aviso de que no tiene validez fiscal | 2 |
| P5 | Conceptos entendibles por el cliente (resultado, no jerga técnica), con el detalle justo | 2 |
| P6 | Forma de pago clara: método, IBAN si es transferencia, anticipo y resto con importe | 2 |
| P7 | Validez y plazo de entrega indicados | 1 |
| P8 | Los servicios recurrentes indican el periodo que cubren | 1 |
