# Comité de revisión (§23 del prompt)

| Agente | Ejecutado | Informe |
|---|---|---|
| POPPER (revisor adversarial) | Sí: un subagente independiente, con acceso de solo lectura salvo su informe, sin ver conclusiones de otros agentes | `POPPER_report.md` |
| GAUSS, BERNSTEIN, SHANNON, TURING, KOLMOGOROV, GÖDEL, BAYES, CURIE, EDITOR | **No ejecutados** en esta fase (se priorizó la falsación; sus funciones las cubren por ahora la enumeración exacta, Lean y la auditoría de prioridad) | — |

Estas revisiones internas asistidas por IA **no equivalen** a revisión científica externa por expertos humanos.

## Respuesta a POPPER

| Hallazgo | Veredicto propio | Acción |
|---|---|---|
| A. Regla "influyente" dependiente de valores invalida Teoremas 5 y 6 | **Aceptado** (reproducido: 3/8 frente a 1/2) | API restringida a `shared_rule ∈ {all, all_but_last, custom}` con requisito de conjunto de parada documentado; test negativo y test positivo de `all_but_last`; documento y erratas corregidos |
| B1. Unión sobre $2^q$ máscaras innecesaria | **Aceptado** | Radio de Maurer en la máscara fija (`maurer_fixed_target_radius`); documento corregido; análisis del piloto con el radio corregido |
| B2. Precisión no controlada | **Aceptado** | Afirmaciones restringidas a validez; precisión añadida como problema abierto |
| C. Dureza solo exacta; caso del estimador clásico | **Aceptado** | Alcance reescrito; etiqueta [CONOCIDO]; dureza de aproximación como problema abierto |
| D. Etiquetas Lean sobredimensionadas | **Aceptado** | Etiquetas precisadas; en la fase 3 el hueco principal se cerró: Teorema 5 formalizado de extremo a extremo (`OverlapTheorem.lean`) |
| E. Anticipación (Metelli 2018; Thomas 2015; Kuzborskij 2021) | **Aceptado como riesgo** | Registros verificados y añadidos a la bibliografía y a la matriz de novedad (texto completo aún no leído) |
| Hipótesis de la cota de cruce en el corpus original | Matiz | En el corpus la "coordenada" es el índice de partición por configuración, independiente entre configuraciones dado el prefijo (por construcción: `rng.integers(0, R, n)`), así que la hipótesis se cumple en el mundo del estudio; la dependencia física entre configuraciones vía la tabla está dentro de $g(x,r)$, no en el campo |

## Fase 8 (18-12-2026)

| Agente | Ejecutado | Informe |
|---|---|---|
| Auditoría de prioridad (GAUSS/EDITOR) | Sí: subagente independiente que leyó el texto completo de 6 artículos de arXiv; otros 2 (Jiang–Li 2016, Guo et al. 2017) se descargaron y se consultaron en los pasajes pertinentes | resumido en `paper/novelty_assessment.md` |
| Requisitos editoriales (EDITOR) | Parcial: el agente web no pudo acceder; las páginas se descargaron por el proxy y se leyeron directamente | `paper/submission_checklist.md` §1 |
| Reviewer 2 (POPPER + EDITOR) | Sí: subagente independiente, solo lectura salvo su informe, con scripts de comprobación propios | `paper/reviewer_2_report.md`; respuesta en `paper/reviewer_2_response.md` |
| GAUSS, BERNSTEIN, SHANNON, TURING, KOLMOGOROV, GÖDEL, BAYES, CURIE | No ejecutados por separado en esta fase | — |

Recordatorio: estas revisiones asistidas por IA **no equivalen** a revisión externa por expertos humanos.
