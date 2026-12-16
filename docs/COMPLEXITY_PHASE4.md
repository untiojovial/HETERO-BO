# Fase 4 — Complejidad: garantías basadas en estructura y sus límites

*16-12-2026. Criterio de la tabla GO/NO-GO (§24): "Garantía no trivial basada en estructura". Etiquetas como
en `docs/MATH_PHASE1_2.md`. $d$ = solapamiento efectivo (revelaciones compartidas influyentes), $q$ =
revelaciones influyentes, $v=2/(1+\pi)$ ($v_R=2R/(R+1)$ con marginales uniformes), $\kappa$ = factor local de
§7.7, $w$ = anchura inducida del grafo de interacción de los episodios.*

---

## C.1 Cotas superiores estadísticas (validez) — resumen [DEM]

| Objetivo | Simulaciones suficientes para un certificado superior **válido** con radio $\varepsilon$ | Fuente |
|---|---|---|
| Todo el cubo, con truncamiento (sin hipótesis sobre $M$) | $n=\lceil2v^d\log(K/\gamma)/\varepsilon^2\rceil$; sesgo $\le\max_m\mathbb P_m(M>d)$ | §7.4–7.5 de `MATH_PHASE1_2.md` |
| Caja $\prod_t[r-\eta,r+\eta]$, $\eta^2\le1/(\kappa d)$ | $n=O(\log(K/\gamma)/\varepsilon^2)$ | §7.7 |

Ambas son válidas para la **máscara maximizadora fija** (sin unión sobre $2^q$), con radio independiente de
$m$: compatibles con la factorización que exige el resolvedor (C.5).

## C.2 Precisión (no solo validez) [DEM][ENUM]

**Proposición C.2.** Con $X_i=D_iW_{i,m}\in[0,b]$, $\mathbb EX^2\le s^2$, y Bernstein bilateral con unión sobre
las $2^q$ máscaras ($L=q\log2+\log(2/\gamma)$), con probabilidad $\ge1-\gamma$ simultáneamente
$\lvert\hat a_m-a_m\rvert\le r_B=\sqrt{2s^2L/n}+2bL/(3n)$, luego
$$R_{\rm het}\le\max_m\hat a_m+r_M\quad\text{y}\quad\max_m\hat a_m+r_M-R_{\rm het}\le r_B+r_M\le2r_B .$$
*Prueba.* $\max_m\hat a_m\le\max_m(a_m+r_B)=R_{\rm het}+r_B$. □ Precisión $\varepsilon$ exige
$n=O\big((s^2/\varepsilon^2+b/\varepsilon)(q+\log(1/\gamma))\big)$.

| Objetivo | $s^2$ | $b$ (rango de los pesos) | Precisión |
|---|---|---|---|
| Cubo | $v^d$ | $2^d$ | $O((v^d/\varepsilon^2+2^d/\varepsilon)(q+\log\frac1\gamma))$ |
| Caja, $r=1/2$, semiancho $\eta$ | $(1+\kappa\eta^2)^d$ | $(1+2\eta)^d\le e^{2\eta d}$ | con $\eta=c/\sqrt{\kappa d}$: $s^2\le e^{c^2}$, $b\le e^{2c\sqrt{d/\kappa}}$ (subexponencial) |

El término de rango **sí** aparece para la precisión: la simulación de la revisión adversarial mostró que el
exceso de $\max_m\hat a_m$ crece con $d$ (`audits/POPPER_report.md`, B). Con mediana de medias se eliminaría
estadísticamente, pero el máximo de medianas no es una suma de productos; la cota computable
$\max_m\mathrm{MoM}_m\le\mathrm{mediana}_k\max_m B_k(m)$ es válida y su precisión es [CONJ].

**Piloto (exploratorio, `results/pilot/precision_box.json`).** Intervalo de dos lados $[L,U]$ para el supremo
en la caja (prob. $\ge1-2\gamma$), 3.000 episodios, 12 datasets de P1:

| $\eta$ | 0,05 | 0,10 | 0,15 | 0,20 |
|---|---:|---:|---:|---:|
| Anchura mediana, mezcla | 0,060 | 0,069 | 0,085 | 0,113 |
| Anchura mediana, ICM | 0,067 | 0,077 | 0,095 | 0,124 |

El certificado local es válido **y** preciso con presupuestos del orden del estudio original.

## C.3 Cota inferior: el factor $v^d$ es inevitable para el muestreo de importancia [DEM][LEAN][ENUM]

**Teorema L1.** Sea un mundo con $d$ revelaciones de B, todas compartidas en toda trayectoria, con valor de
referencia de masa $\pi$ en $P$. Para **cualquier** propuesta por revelación $Q_t(\cdot\mid\text{pasado})$
(arbitraria y adaptativa; no hace falta que sea una mezcla) con $Q_t\gg$ los objetivos,
$$\max_m\mathbb E_Q[W_m^2]\ \ge\ \Big(\frac2{1+\pi}\Big)^d ,$$
con igualdad para la mezcla $\tfrac12\delta_x+\tfrac12P$.

*Prueba.* Sea $\mu$ la ley producto sobre máscaras con $\mu_0=\frac1{2(1+\pi)}$, $\mu_1=1-\mu_0$. En cada
trayectoria, $\sum_m\mu(m)W_m^2=\prod_t(\mu_0w_t(0)^2+\mu_1w_t(1)^2)$ (`prod_mix_eq_sum`). Condicionando paso a
paso, $\mathbb E[\mu_0w_t(0)^2+\mu_1w_t(1)^2\mid\text{pasado}]=\mu_0V_0(Q_t)+\mu_1V_1(Q_t)$. Por
Cauchy–Schwarz fuera de $x$ (`refresh_lower`) y la identidad
$(1+\pi)^2(1-p)+(1-\pi)^2p-4p(1-p)=(1+\pi-2p)^2$, esto es $\ge2/(1+\pi)$ para todo $Q_t$
(`weighted_step`, igualdad en $p=(1+\pi)/2$: `weighted_step_eq`). La recursión da $\ge v^d$
(`mix_moment_ge`), y $\max_m\ge$ media ponderada. □ (Es una aplicación del teorema minimax: $\mu^*$ es la
estrategia de peor caso del adversario y $\lambda=1/2$ la del experimentador.)

*Enumeración:* 60 propuestas adaptativas aleatorias (no mezclas), $R\in\{2,3\}$, $d\le3$: 0 violaciones; la
mezcla $\tfrac12$ alcanza la cota en los 60 casos (`tests/test_complexity.py`).

**Corolarios.** (i) En el mundo con $D$ independiente de todo y $\mathbb P(D=1)=a$, el estimador IS de alguna
máscara tiene ECM $\ge(a\,v^d-a^2)/n$: para precisión $\varepsilon$ en todas las máscaras,
$n\ge(av^d-a^2)/\varepsilon^2$. **La dependencia $v^d$ de C.1 es óptima dentro de la clase IS** (y $\lambda=1/2$
la alcanza). (ii) Con el peso de la moneda latente (sin marginalizar), $\mathbb E[W'^2_m]=1/q(m)$ y
$\max_m\ge2^d$: la marginalización es la que baja de $2^d$ a $v^d$.

**Alcance.** L1 es una cota para **estimadores de tipo IS**, no para cualquier experimento. Una cota inferior
intrínseca (cualquier diseño, cualquier estimador) en la clase **realizable** es [CONJ]. Observación: las
"agujas" que harían falta para forzar $2^d$ requieren eventos de daño del tipo "el patrón de coincidencias es
$m^*$", que no son de la forma umbral $\mathbf 1\{g(Y)>f(X)+\delta\}$. Con costes que implementan un AND por
umbral, el cociente entre máscaras con riesgo $\ge\alpha$ queda acotado por $\approx1/\alpha$. Es posible que
la complejidad intrínseca en la clase realizable sea mucho menor que $v^d$; no lo hemos demostrado.

## C.4 Cota inferior computacional (recordatorio, fase 2) [DEM][ENUM]

Calcular exactamente $R_{\rm het}$ (o con precisión $O(1/\lvert E\rvert)$) es NP-difícil aun con $d=2$
(reducción de MAX-CUT, `hardness.py`). La dureza a precisión constante es [CONJ].

## C.5 Algoritmo parametrizado por la anchura de árbol [DEM][ENUM]

El estimador es **aditivo en episodios**: $\hat H(m)=\sum_ic_i\prod_{t\in S_i}w_{it}(m_t)$, con $S_i$ las ranuras
compartidas del episodio $i$. Agrupando episodios por alcance (como mucho $F\le\min(n,\#\text{alcances})$
factores), su máximo es un problema MAP max-suma en un grafo de factores. La eliminación de variables con un
orden de anchura inducida $w$ cuesta $O(F\,2^{w+1})$ en tiempo y $O(2^{w+1})$ en memoria (`ve_maximize`,
orden *min-fill*; 0 discrepancias frente a fuerza bruta en 450 instancias).

**Resultado conjunto (objetivo del §28, versión demostrada).**
$$N_{\rm sim}=\Big\lceil\frac{2v^d\log(K/\gamma)}{\varepsilon^2}\Big\rceil\ \text{(validez)},\qquad
T_{\rm solve}=O(F\,2^{w+1}),$$
compatibles porque el radio no depende de $m$ y el estimador es suma de factores. (Para **precisión** se añade
$(q+\log\frac1\gamma)$ y el término de rango, C.2.) La forma pedida en el §28, $O(\frac{v^d}{\varepsilon^2}(q+\log\frac1\gamma))$,
se mejora para la validez (sin $q$) y se confirma, con término de rango, para la precisión.

**Escalabilidad** (`results/exact/scalability.json`; 2.000 episodios, $R=10$, 3 réplicas):

| Estructura de solapamiento | $q$ | $w$ | Eliminación de variables | Ramificación (2·10⁵ nodos) |
|---|---|---|---|---|
| Piloto real (P1) | 11 | 10 | 0,03 s | completa, 0,006 s |
| Bandas, $d=3$ / $d=6$ | 12–48 | 2 / 5 | 0,01–0,03 s en todo el rango | completa hasta $q=16$; interrumpida desde $q=24$ (hueco 0,07–2,7) |
| Aleatoria, $d=3$ | 12 / 16 / 24 / 32 / 48 | 11 / 15 / 21–22 / 27–28 / 39 | 0,01 s / 0,02 s / 1,4–2,8 s / omitido / omitido | completa hasta 16; hueco 0,03–0,4 después |
| Aleatoria, $d=6$ | 24 / 32 / 48 | 23 / 31 / 46 | omitido ($w>22$: tablas de $2^{w+1}$ reales no caben en memoria) | hueco 0,08–2,1 |

*Lectura.* Con $q=11$ todo es trivial. La anchura (no $d$ ni $q$) decide la viabilidad exacta. Con
solapamientos sin estructura y $q\gtrsim24$, el máximo exacto es inviable y la ramificación solo da una cota
superior con hueco (el certificado sigue siendo **válido**, pero menos preciso). Para $q=26$ (presupuesto 30)
habrá que medir $w$ en trazas reales.

## C.6 Decisión de la fase 4

**Criterio cumplido: GO.**
* Garantía no trivial basada en estructura: $N_{\rm sim}\propto v^d$ (con truncamiento, sin hipótesis) y
  $\propto e^{c^2}$ en cajas de semiancho $c/\sqrt{\kappa d}$; $T_{\rm solve}\propto2^{w}$.
* Límites demostrados: $v^d$ es **óptimo** para IS (Teorema L1, Lean) y el cálculo exacto es NP-difícil con
  $d=2$.
* Abierto: cota inferior intrínseca en la clase realizable; precisión sin término de rango con un
  resolvedor eficiente; dureza de aproximación.

**Implicación para el artículo.** El "principio del solapamiento efectivo" del §28 queda como teorema en su
forma de validez, con su cota inferior IS correspondiente. Pero en los datos de Coupled-Harm-BO el
solapamiento es casi completo ($d\approx q$), así que la contribución empírica sigue siendo el radio de
robustez certificable alrededor de los niveles escalares.
