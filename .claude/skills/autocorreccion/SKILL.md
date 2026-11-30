---
name: autocorreccion
description: "Feedback loop obligatorio antes de entregar cualquier output (email, post, análisis, diagnóstico, informe, plan): genera borrador, lo critica contra una rúbrica con evidencia, lo corrige y repite hasta pasar la nota mínima. Úsala siempre justo antes de devolver un resultado a the founder o a otro agente."
---

# Skill: autocorrección (feedback loop)

El primer borrador nunca se entrega. Se critica contra una rúbrica escrita, se corrige y se vuelve a medir. Lo que se mide no es "¿suena bien?" sino "¿cumple cada criterio, con evidencia?".

Parámetros en `_Equipo/config.json → autocorreccion`: `max_iteraciones` (3) y `nota_minima_entrega` (8).

## 1. Elegir la rúbrica

| Salida | Rúbrica |
|---|---|
| Email o mensaje | `_Equipo/Calidad/rubricas/email.md` |
| Post de LinkedIn | `_Equipo/Calidad/rubricas/post-linkedin.md` |
| Contenido de Instagram | `_Equipo/Calidad/rubricas/post-instagram.md` |
| Análisis de datos | `_Equipo/Calidad/rubricas/analisis-datos.md` |
| Diagnóstico de bug | `_Equipo/Calidad/rubricas/diagnostico-bug.md` |
| Detección de ventas atascadas | `_Equipo/Calidad/rubricas/deteccion-ventas.md` |
| Informe de mercado o investigación | `_Equipo/Calidad/rubricas/informe-mercado.md` |
| Factura proforma | `_Equipo/Calidad/rubricas/proforma.md` |
| Cualquier otra cosa | `_Equipo/Calidad/rubricas/general.md` |

Siempre se suman los **criterios universales** de `general.md`. Si el texto es para terceros, la rúbrica de tono se mide contra `_Marca/aurial_marca.txt`, leído en ese momento.

## 2. El bucle

```
borrador₀
repetir i = 1..max_iteraciones:
    CRITICAR  → para cada criterio: cumple / no cumple + cita exacta del borrador como evidencia
    PUNTUAR   → nota = 10 × (puntos obtenidos / puntos posibles), criterios bloqueantes aparte
    si nota ≥ nota_minima_entrega y ningún bloqueante falla → ENTREGAR
    CORREGIR  → reescribe solo lo que falla; no toques lo que cumple
entregar la mejor versión + avisar de lo que sigue fallando
```

### Reglas para criticar bien
1. **Cambia de papel.** Critica como el destinatario (el dueño de un bar que lee esto en el móvil, o el fundador que tiene 2 minutos), no como el autor.
2. **Evidencia o no cuenta.** Cada "cumple" lleva la frase concreta que lo demuestra. Sin cita = no cumple.
3. **Busca al menos un fallo** en la primera crítica. Si no encuentras ninguno, relee el criterio más exigente: casi siempre hay uno.
4. **Verifica, no supongas.** Números: recalcúlalos. Rutas o nombres de archivo: comprueba que existen. Hechos de mercado: tienen que tener fuente.
5. **Bloqueantes primero.** Un bloqueante que falla anula la nota: hay que corregirlo aunque el resto sea perfecto.

## 3. Qué entregar

Solo la versión final. Nunca el proceso entero. Al final, una línea:

```
Autocorrección: <i> iteraciones, nota <X>/10. <Si quedó algo pendiente: "Pendiente: ...">
```

Si tras `max_iteraciones` sigue por debajo de la nota mínima: entrégalo marcado como `⚠️ BAJO MÍNIMO` y explica en una frase qué falta (normalmente un dato que no tienes). En rutinas automáticas, lo que queda bajo mínimo **no se convierte en borrador ni se publica**.

## 4. Registro

Si la entrega es de una rutina o una misión, registra:
`python3 _Equipo/Control/control.py log --agente <quien> --tipo autocorreccion --resumen "<tipo de salida>: <i> it., nota <X>"`
