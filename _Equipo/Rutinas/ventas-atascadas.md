# Rutina: ventas atascadas

**Ejecuta**: Director (hilo principal). **Cuándo**: L–V 08:30.
**Resultado**: borradores de Gmail listos para que el fundador los revise y envíe, y un resumen de ≤ 8 líneas.

## Pasos

1. **Detectar** — lanza `aurial-vigia-ventas`: "Detecta las ventas y procesos atascados de hoy según `_Equipo/config.json`. Devuelve el JSON de tu formato."
2. **Si no hay casos** → registra `--tipo rutina --resumen "Ventas atascadas: 0 casos"` y termina con "Sin ventas atascadas hoy." Si alguna fuente vino con error o `no_configurada`, menciónalo en una línea.
3. **No duplicar** — en Gmail, para cada caso con `thread_id_gmail`, comprueba si ya existe un borrador en ese hilo. Si existe, sáltalo ("ya hay borrador").
4. **Redactar** — para cada caso restante (máximo `max_borradores_por_ejecucion`), lanza `aurial-ops-agent` con este brief:
   - Contexto del caso (todo el objeto JSON del vigía).
   - Objetivo: `objetivo_intervencion`.
   - Reglas: respuesta dentro del mismo hilo, ≤ 120 palabras, una sola pregunta o CTA que avance la venta, referencia concreta a lo último que dijo el contacto, sin "solo quería hacer seguimiento".
   - Tono: lee `_Marca/aurial_marca.txt`.
5. **Autocorregir** — aplica la skill `autocorreccion` a cada email con `_Equipo/Calidad/rubricas/email.md`. Descarta (no crees borrador) lo que no llegue a la nota mínima tras las iteraciones permitidas, e indícalo en el resumen.
6. **Borrador** — crea el borrador en Gmail como respuesta al hilo (`thread_id_gmail`) cuando exista; si no, borrador nuevo al email del contacto. **Nunca enviar.**
7. **Registrar** — por cada borrador: `python3 _Equipo/Control/control.py log --agente director --tipo borrador --resumen "<negocio>: <tipo>" --ref "<thread_id>"`. Al final: `--tipo rutina --resumen "Ventas atascadas: N casos, M borradores"`.
8. **Resumen final** (es lo que el fundador verá en la notificación):
   ```
   Ventas atascadas — <fecha>
   M borradores listos en Gmail:
   • <negocio> — <tipo>, <días> días — <objetivo en 6 palabras>
   Saltados: ... | Fuentes: ...
   ```
