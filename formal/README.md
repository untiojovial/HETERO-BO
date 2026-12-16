# Formalización Lean 4 de HETERO-BO

Lean `v4.19.0`, Mathlib `v4.19.0` (misma versión que BO_CHARGE_BATTERY, PRISM-BO y NEW_BO_IDEA).
`lake build` compila todo; `HeteroBO/Axioms.lean` imprime los axiomas de los 31 teoremas principales: todos
dependen solo de `propext`, `Classical.choice`, `Quot.sound` (los recuentos exactos, de ninguno).
Sin `sorry`, `admit` ni axiomas propios.

| Fichero | Contenido | Resultado del documento |
|---|---|---|
| `Definitions.lean` | máscaras como `Finset (Fin q)`, `maskProb`, `harm`, suma 1 | Teorema 1 (forma de mezcla) |
| `VertexExtrema.lean` | `isGreatest_harm`, `isLeast_harm` | Teorema 2 |
| `DiagonalRestriction.lean` | `harm_diagonal_bernstein`, `diagonal_eq_of_stratumSum_eq` | §4 |
| `NonIdentifiability.lean` | enumeración de 2592 casos, misma curva de daño (δ = 0), `no_curve_based_decision`, `minimax_error` | Teorema 3 (la igualdad de la **ley conjunta** de costes es solo ENUM) |
| `PartialIdentification.lean` | `stratumMean_le`, `coeff_le_min` | Prop. 4 |
| `CrossingBound.lean` | `crossing_sq`, `crossing_sqrt`, `harm_zero_of_indep_zero`, `mixture_bound` | Prop. 7.1 (núcleo finito) |
| `LocalMinimax.lean` | `refresh_lower`, `minimax_lower`, `minimax_attained`, `lambda_star`, `local_second_moment`, `kappa_half_uniform` | Prop. 9.1, Teorema 7.7 (factor local) |
| `ImportanceIdentity.lean` | `change_of_measure`: identidad genérica de IS secuencial (historias finitas, núcleos adaptativos, parada) | Teorema 5 (solo el paso genérico; el paso «objetivo = propuesta fuera de las ranuras compartidas», que exige conjunto de parada, no está formalizado) |
| `OverlapMoments.lean` | `second_moment_le` (con la cota local como hipótesis), `uniform_local_moments` | Teorema 9.1 |
| `Truncation.lean` | `truncation_sandwich`, `harm_tail_le` | Teorema 6 (paso algebraico) |
| `Identification.lean` | `swap_pointwise`, `swap_identity`, `reverse_crossing`, `asymmetry_core` | Fase 2, I.3–I.5 |
| `BranchBound.lean` | `objective_le_partialBound`, `completion_le` | §8.1 |

**Lo que NO está formalizado:** el paso de modelado probabilístico que identifica los núcleos `P`, `Q` con el
modelo de mundos (independencia de coordenadas, traza de A), la invariancia de marginales en la cota de
cruce, el encadenamiento detenido/no detenido del Teorema 6, la concentración (Maurer/Bernstein), las
reducciones de NP-dificultad y la optimalidad de $\sqrt2$. Están demostrados en `docs/MATH_PHASE1_2.md`.

Nota de entorno: la caché de Mathlib no era accesible desde el entorno de desarrollo; Mathlib se compiló desde
la fuente (solo los módulos importados).
