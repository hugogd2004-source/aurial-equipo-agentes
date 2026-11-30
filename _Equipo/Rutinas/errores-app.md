# Rutina: errores de la app de pádel

**Ejecuta**: Director (hilo principal). **Cuándo**: L–V 09:00.
**Resultado**: diagnóstico + fix propuesto comentado en cada issue nuevo, y un resumen.

## Pasos

1. **Precondiciones** — lee `_Equipo/config.json → app_padel`.
   - `repo_github` vacío → registra `--tipo rutina --estado pendiente --resumen "Errores app: sin repo configurado"` y termina con "App de pádel sin repo configurado. Nada que revisar."
   - `gh auth status` falla → igual, con "gh no instalado o sin sesión".
2. **Buscar pendientes** — `gh issue list --repo <repo> --label <etiqueta_errores> --state open --json number,title,createdAt,comments,labels --limit 20`. Pendiente = sin la etiqueta `diagnosticado`. Ordena: severidad aparente (crash/pagos/reservas primero), luego antigüedad. Toma como máximo `max_issues_por_ejecucion`.
3. **Diagnosticar** — por cada issue, lanza `aurial-vigia-errores`: "Diagnostica el issue #<n> del repo <repo>. Devuelve tu formato completo."
4. **Autocorregir** — aplica `autocorreccion` con `_Equipo/Calidad/rubricas/diagnostico-bug.md`. Si la confianza es `baja`, el comentario pide la información que falta en vez de proponer fix.
5. **Publicar en el issue** — `gh issue comment <n> --repo <repo> --body-file <archivo temporal>` con el diagnóstico. Añade la etiqueta `diagnosticado` (créala si no existe: `gh label create diagnosticado --repo <repo>`).
   - Si `permitir_pr_borrador` es `true` y la confianza es `alta`: el vigía abre PR en borrador en `fix/<n>-<slug>`. Nunca merge.
6. **Severidad crítica** — además de comentar, ponla la primera en el resumen con "⚠️ CRÍTICO".
7. **Registrar** — por issue: `--tipo tarea --resumen "Issue #<n>: <causa en 8 palabras>" --ref "<url del issue>"`. Al final: `--tipo rutina --resumen "Errores app: N diagnosticados"`.
8. **Resumen final**:
   ```
   Errores app — <fecha>
   • #<n> <título> — <severidad>, confianza <x> — <causa corta>
   Prompts para Cursor listos en cada issue.
   ```
