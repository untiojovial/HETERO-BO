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
