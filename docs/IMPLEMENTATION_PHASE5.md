# Fase 5 — Implementación: coincidencia con la enumeración exacta

*16-12-2026. Criterio de la tabla GO/NO-GO (§24): "Coincidencia con enumeración exacta".*

## I. Arquitectura

| Módulo | Función | Prompt §17 |
|---|---|---|
| `masks.py`, `coupling.py` | máscaras, polinomio multiafín, diagonal, máximo certificado de Bernstein | `masks`, `coupling` |
| `worlds.py`, `trajectories.py` | motor exacto (racional) de mundos adaptativos; mundos aleatorios | `worlds`, `trajectories` |
| `importance.py`, `reuse.py` | propuesta por solapamiento, pesos, momentos, truncamiento exacto; máscaras espaciales y adaptativas | `overlap`, `importance`, `moments`, `truncation` |
| `simulate.py` | ley exacta de registros (`path_table`) y muestreador en vivo (`simulate`) | — |
| `certificates.py`, `cli.py` | **canal de certificación**: registros → certificado global truncado, certificado local con intervalo de dos lados; despacho de resolvedores; `heterobo-certify` | `certificates` |
| `concentration.py` | radios de Bernstein y Maurer | `concentration` |
| `branch_bound.py`, `complexity.py` | ramificación certificada; eliminación de variables con anchura inducida | `branch_bound`, `factor_graph` |
| `partial_bounds.py`, `realizability.py`, `identifiability.py`, `hardness.py` | identificación (fase 2) y dureza | `identifiability`, `partial_bounds` |

**No implementados** (fases posteriores del prompt, §14–15): `sensitivity`, `acquisition`, `optimizer`. No se han
creado ficheros vacíos. Implementación en Rust: no (opcional; la versión de referencia en Python basta, véanse
los tiempos de I.4).

## II. Validación frente a la enumeración exacta (Estudio A)

| Punto del Estudio A | Comprobación | Escala | Discrepancias |
|---|---|---|---|
| 1. Normalización | $\sum_m P(M=m)=1$ (Lean), $\mathbb E_Q[W]=1$ | todos los mundos de prueba | 0 |
| 2. Cambio de medida = simulación directa | Teorema 5 (cronológicas, espaciales, adaptativas), $\boldsymbol\rho$ heterogéneo | ≈37.000 + tests Hypothesis | 0 |
| 3. Segundo momento | martingala exacta, $\le v^d$, truncado $\le v^d$, cota inferior L1 | 6.000 + 1.920 + 60 | 0 |
| 4. Cotas truncadas | $L\le a\le U$, $U-L=\mathbb P_m(M>d)$ | 22.800 | 0 |
| 5. Optimizador combinatorio | B&B y eliminación de variables frente a fuerza bruta | 850 instancias | 0 |
| 6. **Cobertura estadística** | ver III | 8.400 certificados de cada tipo | 0 fallos |
| Canal completo | `path_table` reproduce $a_m$ exactos; el muestreador en vivo coincide con la ley exacta; la biblioteca reproduce `pilot_analysis.json` | tests | 0 |

## III. Cobertura (`experiments/exact/coverage_study.py`, `results/exact/coverage.json`)

21 mundos con riesgo conocido exactamente: 18 árboles adaptativos (solapamiento nulo, mixto y completo;
marginales uniformes y no uniformes; con y sin prefijo) y 3 micro-mundos GP con las políticas archivadas.
Episodios i.i.d. de la ley exacta; 200 repeticiones por mundo y tamaño; $\gamma=0{,}05$.

| | $n=300$ | $n=3000$ |
|---|---:|---:|
| Certificado global $<R_{\rm het}$ (objetivo $\le5\,\%$) | 0/4.200 | 0/4.200 |
| Certificado local $U<\sup_{\rm caja}$, $\eta\in\{0{,}1;0{,}2\}$ (objetivo $\le5\,\%$) | 0/8.400 | 0/8.400 |
| $\sup_{\rm caja}\notin[L,U]$ (objetivo $\le10\,\%$) | 0/8.400 | 0/8.400 |
| Exceso mediano del certificado global sobre $R_{\rm het}$ | 0,24 | 0,074 |
| Sesgo máximo $\lvert\bar{\hat a}_m-a_m\rvert$ (media de 200 repeticiones) | $\le0{,}0054$ | $\le0{,}0024$ |

Con 0/200 por mundo, la tasa de fallo es $<1{,}5\,\%$ por mundo con confianza del 95 %. **Los certificados son
conservadores** (Maurer y Bernstein con constantes de peor caso, y el $\max$ sobre máscaras sobrestima): son
válidos pero pierden potencia; reducir el conservadurismo sin perder validez (p. ej. Bernstein empírico o
secuencias de confianza) queda para la fase 6.

## IV. Rendimiento (CPU de un núcleo)

| Operación | Tiempo |
|---|---|
| Certificado global (5 profundidades), $n=3000$, $q=11$ | 0,38 s |
| Certificado local (4 anchos), mismo tamaño | 0,013 s |
| Muestreador en vivo, mundo de árboles | ≈57 µs/episodio |
| Episodio real (GP-EI + mezcla, BLAS de 1 hilo) | ≈25 ms |

El cuello de botella es la simulación de los optimizadores, no la certificación.

## V. Requisitos de ingeniería (§17)

| Requisito | Estado |
|---|---|
| Python 3.12, NumPy, SciPy | sí (`.venv`, `requirements-lock.txt`) |
| Aritmética racional para verificación | sí (`fractions` en todo el motor exacto) |
| Tipado estático | sí (`mypy --strict`, 18 ficheros sin errores) |
| Pruebas unitarias y generativas (Hypothesis) | sí (35 pruebas) |
| Regresión | sí (ejemplos del prompt, análisis del piloto) |
| Determinismo | semillas fijas en todos los experimentos |
| Integración continua | `.github/workflows/ci.yml` (Python + Lean) |
| Dependencias fijadas, hashes SHA-256 | `requirements-lock.txt`, `protocols/FROZEN_CODE.sha256`, `results/*/SHA256SUMS`, `reference/upstream_manifest.json` |
| Paralelización controlada | `multiprocessing.Pool` con BLAS de un hilo (la sobresuscripción de hilos multiplicaba el tiempo ×10; documentado) |
| CLI | `heterobo-certify records.npz --prefix transfer --R 10` |

## VI. Decisión de la fase 5

**Criterio cumplido: GO.** La implementación coincide con la enumeración exacta en todos los puntos del
Estudio A (cero discrepancias algebraicas), y los procedimientos estadísticos tienen la cobertura nominal (con
margen). Pasa a la fase 6 (piloto) con dos tareas: reducir el conservadurismo y congelar H3′–H5.
