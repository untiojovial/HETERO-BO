# HETERO-BO — Fases 1 y 2: formalización, demostraciones, contraejemplos y estado de cada afirmación

*Versión 0.1, 16-12-2026. Documento de trabajo en español. Cada resultado lleva una etiqueta de estado:*

| Etiqueta | Significado |
|---|---|
| **[DEM]** | Demostrado matemáticamente en este documento |
| **[LEAN]** | Además, verificado en Lean 4.19 + Mathlib v4.19.0 (`formal/HeteroBO/`, `lake build` sin `sorry`, solo axiomas estándar) |
| **[ENUM]** | Comprobado por enumeración exacta en aritmética racional (no sustituye a la demostración) |
| **[CONJ]** | Conjetura o problema abierto |
| **[CONOCIDO]** | Resultado clásico o anticipado en la literatura; no se reivindica |

Referencias de código: `src/heterobo/*.py`; resultados: `results/exact/*.json`; formalización: `formal/HeteroBO/*.lean`.

---

## 0. Resumen ejecutivo

1. **La representación multiafín y la reducción a vértices son correctas y elementales** [DEM][LEAN][CONOCIDO]
   (Rosenberg 1972; Boros–Hammer 2002). No son contribución.
2. **No identificabilidad (Teorema 3)** [DEM][LEAN][ENUM]. Se reproduce el contraejemplo del prompt y se
   refuerza: los dos mundos tienen **la misma ley conjunta de $(C_A,C_B)$ para todo nivel escalar $\rho$**, no
   solo la misma curva de daño; por tanto ningún funcional de la evaluación escalar (curva para todo $\delta$,
   PoI, diferencia de medias, marginales) los distingue. Se construyen además versiones **sin prefijo
   aleatorio** (R = 3) y una que cruza exactamente $\alpha = 0{,}10$.
3. **Realizabilidad con optimizadores reales**: con las políticas archivadas GP-EI local y mezcla de transferencia
   de Coupled-Harm-BO (importadas con verificación de hash), la brecha $R_{\rm het} > R_{\rm hom}$ aparece en el
   5 % de 120 micro-mundos enumerados exactamente, con brecha máxima 0,0154. **No se encontró ningún cambio de
   decisión a $\alpha=0{,}10$** en esa familia. [ENUM]
4. **Cota de cruce $R_{\rm het}\le\sqrt{2p_0}$** [DEM][LEAN]: correcta bajo hipótesis que **sí** se cumplen en el
   modelo de Coupled-Harm-BO (se demuestran). La constante $\sqrt2$ es **óptima** (sucesión de acoplamientos).
   Está dominada por la cota de Makarov cuando se conocen las marginales. Es informativa solo si el daño con
   mundos independientes es muy pequeño ($p_0\le 0{,}005$ para certificar 0,10).
5. **Identidad de cambio de medida por solapamiento (Teorema 5)** [DEM][ENUM] (Lean: solo la identidad genérica
   de IS secuencial) correcta con dos precisiones: hay que condicionar en la **traza** de A, no en el campo
   completo, y el conjunto compartido $S_A$ debe ser un **conjunto de parada** (todas las lecturas de A, o todas
   menos la última si $C_A$ no depende de su valor). **Corrección tras la revisión adversarial:** una regla
   "influyente" que depende de los valores (p. ej. "cambiar $X_j$ cambia $C_A$ en este camino") sesga la
   identidad en ambos sentidos (contraejemplo exacto 3/8 frente a 1/2, `audits/POPPER_report.md`).
6. **Minimax del segundo momento**: $\lambda^*=1/2$ es óptimo **globalmente** (sobre todas las propuestas, no
   solo mezclas) y **para cualquier marginal discreta**, con valor $V^*=2/(1+P_j(x))$ [DEM][LEAN]. Es una mezcla
   defensiva (Hesterberg 1995) con peso 1/2: el dispositivo es conocido; la optimalidad minimax para la familia
   de dos objetivos $\{\delta_x,P\}$ es elemental.
7. **$\mathbb E_Q[W_m^2]\le v_R^d$** [DEM][LEAN, con los momentos locales como hipótesis demostrada aparte] mediante
   normalización predecible (estructura análoga a las cotas por divergencia de Rényi $D_2$ de Metelli et al.
   2018); **la sustitución ingenua
   $\mathbb E_Q[W^2]\le\mathbb E_Q[v^M]$ es falsa** (contraejemplo exacto con políticas que se sombrean). [ENUM]
8. **Concentración**: constantes de Bernstein verificadas. Para la **validez** del certificado superior
   $R_{\rm het}\le\max_m\hat a_m+r$ basta la desigualdad de Maurer (2003) en la máscara maximizadora **fija**
   (desconocida), sin unión sobre las $2^q$ máscaras ni término de rango: $r=\sqrt{2v_R^d\log(1/\gamma)/n}$. [DEM]
   **La precisión no queda garantizada**: $\max_m\hat a_m$ sobreestima con cola pesada (simulación del revisor:
   exceso $>2\varepsilon$ para $d\ge20$). Antecedentes de cotas unilaterales en evaluación off-policy: Thomas et
   al. (2015), Kuzborskij et al. (2021).
9. **Truncamiento (Teorema 6)** [DEM][LEAN parcial][ENUM]: correcto; combinado con 8 da un certificado superior
   simultáneo sin ninguna hipótesis sobre el solapamiento, con sesgo $\max_m\mathbb P_m(M>d)$.
10. **Complejidad computacional**: calcular **exactamente** (o con precisión $O(1/|E|)$) el riesgo heterogéneo
    máximo es **NP-difícil incluso con solapamiento efectivo $d=2$**, para el riesgo poblacional de políticas
    adaptativas realizables dadas explícitamente (el caso del estimador es optimización pseudo-booleana
    cuadrática clásica). [DEM][ENUM] **No** establece una separación estadística/computacional a precisión
    constante: en estas instancias $R_{\rm het}\in[9/32,5/16]$ y la aproximación aditiva constante es trivial.
11b. **Certificación local** (§7.7): en una caja de semiancho $\eta$ alrededor de un nivel escalar el factor de
    varianza por ranura compartida es $1+\kappa\eta^2$; con $\eta\lesssim1/\sqrt{\kappa d}$ el certificado
    necesita $n=O(\log(1/\gamma)/\varepsilon^2)$, sin dependencia exponencial en $d$. [DEM][LEAN parcial][ENUM]
11. **Modelos cronológico y espacial no son equivalentes** bajo adaptatividad (mismo diagonal, distinto
    supremo: 11/32 frente a 5/16). [ENUM]

**Decisión: GO condicionado** (ver `docs/GO_NO_GO_PHASES_0_2.md`): la contribución publicable es una teoría de
identificación + complejidad (imposibilidad, posibilidad estadística dependiente de $d$, dureza computacional
con $d$ acotado), no un nuevo optimizador BO.

---

## 1. Modelo

### 1.1 Objetos

* Catálogo finito $\mathcal X=\{1,\dots,N\}$. Campos $X=(X_j)$ (referencia) y $Z=(Z_j)$ (fresco),
  independientes, con coordenadas independientes de ley $P_j$.
* Información común $U$ (configuraciones del prefijo, sus observaciones y semillas compartidas),
  independiente de $(X,Z)$. Las coordenadas del prefijo se conservan siempre y se incluyen en $U$.
* $A$ es determinista dado $U$ y opera sobre $X$; su traza es $\mathcal T_A=(J^A_1,X_{J^A_1},\dots)$.
* $B$ es determinista dado $U$. En su $t$-ésima revelación **nueva** (primera lectura de una configuración),
  elige $J_t=\pi_B(U,\mathcal F^B_{t-1})$ y recibe $Y_{J_t}=X_{J_t}$ si $M_t=1$ o $Z_{J_t}$ si $M_t=0$.
  Una configuración revisitada devuelve su primera realización y no consume moneda.
* $q$ = número de revelaciones de $B$ que pueden influir en $C_B$ (las posteriores reciben cualquier valor).
* $D_\delta=\mathbf 1\{C_B-C_A>\delta\}$.
* **Modelo cronológico heterogéneo**: $M_t\sim\mathrm{Ber}(\rho_t)$ independientes entre sí y de $(U,X,Z)$.
* **Modelo espacial**: la moneda se asocia a la configuración $j$ con probabilidad $\rho_j$.

**Verificación en el código original** (`coupled-harm-bo@1016968`, `study/common.py`, `study/episodes.py`,
`phase5/episodes5.py`, `phase5c/band30.py`): presupuesto $T=15$, prefijo $p=3$ (configuraciones uniformes sin
reemplazo, observaciones compartidas: `eta[prefix] = xi[prefix]`), las políticas no repiten consultas
(`a[selected] = -inf`), el coste es el *simple regret* medio de $f$ en las consultas 4…15 y depende de las
configuraciones elegidas, no del valor observado en la última. Por tanto $q=T-p-1=11$ (y $q=26$ con $T=30$,
`band30.py: Q = BUDGET - C.PREFIX - 1`). El acoplamiento original es **espacial** (`u_x < rho`, una uniforme
por configuración), y el manuscrito JMLR (Teorema de Bernstein, apéndice A) demuestra que, con $\rho$ común, es
equivalente en ley al modelo con monedas cronológicas. **Con $\rho$ heterogéneo esa equivalencia se pierde**
(§6.3).

### 1.2 Coeficientes de máscara

Para $m\in\{0,1\}^q$, $a_m=\mathbb P(D_\delta=1\mid\mathrm{do}(M=m))$: probabilidad de daño cuando la máscara
se fija por intervención (bien definida aunque su probabilidad natural sea 0, porque el mecanismo se define
para cada máscara determinista).

---

## 2. Teorema 1 (representación multiafín) [DEM][LEAN]

$$H_\delta(\boldsymbol\rho)=\sum_{m}a_m\prod_t\rho_t^{m_t}(1-\rho_t)^{1-m_t}.$$

*Demostración.* $M$ es independiente de $(U,X,Z)$, luego $\mathbb P(D=1\mid M=m)=a_m$ y la ley total da la
fórmula; $\sum_m\prod_t(\cdot)=\prod_t(\rho_t+1-\rho_t)=1$. La adaptatividad solo afecta a los $a_m$. □

*Lean:* `Definitions.lean` (`maskProb`, `harm`, `sum_maskProb`). La mezcla se toma como definición de $H$; el
paso probabilístico (independencia de las monedas) es la hipótesis de modelado.

## 3. Teorema 2 (reducción a vértices) [DEM][LEAN][CONOCIDO]

En el cubo, $H$ es combinación convexa de los $a_m$ y $H(\text{vértice }m)=a_m$; luego
$\max_{[0,1]^q}H=\max_m a_m$ y $\min_{[0,1]^q}H=\min_m a_m$. En un hiperrectángulo $\prod[l_t,u_t]$, $H$ es
afín en cada coordenada, luego los extremos se alcanzan en los $2^q$ vértices del hiperrectángulo (no en los
$a_m$ en general). *Lean:* `VertexExtrema.lean` (`isGreatest_harm`, `isLeast_harm`). Antecedente: Rosenberg
(1972), Boros y Hammer (2002).

## 4. Restricción diagonal y pérdida de información [DEM][LEAN]

$b_k=\binom qk^{-1}\sum_{|m|=k}a_m$ y $h(\rho)=H(\rho,\dots,\rho)=\sum_k\binom qk\rho^k(1-\rho)^{q-k}b_k$
(`DiagonalRestriction.lean`, `harm_diagonal_bernstein`). La diagonal solo depende de las sumas por estrato
(`diagonal_eq_of_stratumSum_eq`). La aplicación $a\mapsto b$ es sobreyectiva sobre $\mathbb R^{q+1}$, luego su
núcleo tiene dimensión $2^q-q-1$ (67.108.837 para $q=26$). Estos $b_k$ son **exactamente los coeficientes
$a_k$ del manuscrito JMLR** (estratos con un $k$-subconjunto uniforme de ranuras conservadas).

**Ejemplo algebraico de §5.2** [DEM]: $\max h=1/256$ (en $\rho=1/2$, certificado por subdivisión racional) y
$\max H=1$. **No es realizable** como comparación de costes: $p_0=H(0)=0$ y la cota de cruce (§7) obliga a
$R_{\rm het}=0$ (`CrossingBound.lean`, `harm_zero_of_indep_zero`).

---

## 5. No identificabilidad (Teorema 3)

### 5.1 Contraejemplo del prompt [DEM][LEAN para la curva de daño y las decisiones; ENUM para la ley conjunta]

Reproducido con dos implementaciones independientes (motor perezoso `worlds.py` y el script de referencia
literal, `tests/test_examples.py`), y en Lean por enumeración de los $2\cdot6^4=2592$ resultados
(`NonIdentifiability.lean`, `harmCount_het`, `harmCount_control`):

| Máscara | Heterogéneo | Control |
|---|---:|---:|
| 00 | 1/12 | 1/12 |
| 01 | 1/24 | 1/12 |
| 10 | 1/8 | 1/12 |
| 11 | 1/12 | 1/12 |

Derivación (heterogéneo): con $U=0$, daño $\iff Y_1=0\wedge X_1<3$: conservando, $1/6$; refrescando,
$1/6\cdot1/2$; luego $1/12+\rho_1/12$. Con $U=1$, daño $\iff Y_2=3\wedge X_2<3$: conservando, imposible; refrescando,
$1/12$; luego $1/12-\rho_2/12$. Promedio: $H=1/12+(\rho_1-\rho_2)/24$.

**Refuerzo [DEM][ENUM].** La ley conjunta de $(C_A,C_B)$ bajo el acoplamiento escalar es la misma en ambos
mundos para todo $\rho$: es un polinomio de grado $\le2$ en $\rho$ y coincide en 5 puntos
(`counterexamples.py`, C1). En ambos mundos $P(C_A=0)=1/2$, $P(C_B=1)=1/6$ y $P(C_A=0,C_B=1)=1/12$ para
todo $\rho$. Por tanto ningún procedimiento que observe la **evaluación escalar completa** (todas las curvas
para todos los $\delta$, la PoI, las medias o las marginales) puede decidir correctamente en ambos mundos.

**Teorema 3** [DEM][LEAN]. *Existen dos problemas de comparación con idéntica ley escalar de costes para todo
$\rho\in[0,1]$ tales que $\sup_{\boldsymbol\rho}H\le\alpha$ en uno y $>\alpha$ en el otro ($\alpha=0{,}10$).
Toda regla de decisión función de la evaluación escalar se equivoca en uno de ellos; una regla aleatorizada
tiene error máximo $\ge1/2$, con igualdad en $p=1/2$.*
*Demostración.* La regla ve el mismo objeto en ambos mundos; si acepta con probabilidad $p$, los errores son
$p$ (mundo inseguro) y $1-p$ (mundo seguro), y $\max(p,1-p)\ge1/2$. □ (`no_curve_based_decision`,
`minimax_error`.)

*Alcance.* La imposibilidad se refiere a la información escalar. Un experimento que observe máscaras
individuales (estratos heterogéneos) o trazas completas sí distingue los mundos (§8).

### 5.2 Versión sin prefijo aleatorio [ENUM]

Búsqueda exhaustiva sobre costes binarios con $R=3$ (1440 soluciones; ninguna con $R=2$):
$C_A=\mathbf 1\{X_0+X_1\le2\}$, $C_B=\mathbf 1\{Y_1\ge Y_0\}$ dan $a_{00}=a_{11}=2/9$, $a_{10}=4/27$,
$a_{01}=8/27$: diagonal constante $2/9$, máximo $8/27$. Control: $B$ lee coordenadas propias con
$C_B=\mathbf 1\{Y\ge1\}$, $a\equiv2/9$, misma ley conjunta escalar. **Versión que cruza $\alpha=0{,}10$**: A lee
además una coordenada propia de 5 valores y paga 1 si cae en $\{0,1,2\}$: diagonal $4/45\approx0{,}089$,
máximo $16/135\approx0{,}119$, control $4/45$. Sin variable común aleatoria (C3).

### 5.3 Optimizadores reales (GP-EI local frente a mezcla de transferencia) [ENUM]

`experiments/exact/gp_realizability.py`: catálogo de 10 configuraciones en 1-D, tablas de utilidad sintéticas
con $R=3$ particiones, prefijo de 1 configuración compartida, $T=5$, $q=3$ (comprobado con `check_q`), coste =
*simple regret* medio como en el original, políticas archivadas (`AdaptiveTransfer` con y sin fuente,
`floor=0.1`, `k=1`) importadas sin modificar desde el snapshot verificado por SHA-256. Enumeración exacta de los
$2^3$ coeficientes; $R_{\rm hom}$ certificado por subdivisión de de Casteljau racional (tolerancia $10^{-12}$).

| Instancias | Brecha $>0$ | Brecha máxima | Cambios de decisión a $\alpha=0{,}10$ |
|---:|---:|---:|---:|
| 120 | 6 (5 %) | 0,0154 (34/243 frente a ≈0,1245) | 0 |

Interpretación honesta: el fenómeno **existe** con optimizadores BO reales (para todo $\alpha$ en
$[R_{\rm hom},R_{\rm het})$ hay cambio de decisión), pero en esta microfamilia la brecha es pequeña. Esto
**no** estima su frecuencia en el corpus HPO real (Estudio D) y sugiere que la subclase realizable está lejos
del peor caso algebraico: motiva las cotas de realizabilidad de §7.

---

## 6. Identificación parcial

> **Ampliado en `docs/IDENTIFICATION_PHASE2.md`** (fase 2): Makarov es agudo en la clase realizable y domina a
> toda cota de una sola máscara (incluidas la de cruce y la espectral); restricciones multi-máscara nuevas
> (intercambio, asimetría aguda); el LP con la curva escalar no es agudo; las cotas marginales son vacías en P1.

### 6.1 Proposición 4 [DEM][LEAN]

Con solo $b$ y $a_m\in[0,1]$: $\max_kb_k\le R_{\rm het}\le\max_k\min\{1,N_kb_k\}$. Ambas cotas son **agudas**
en la clase algebraica: igualdad inferior repartiendo uniformemente cada estrato, superior concentrando masa
en un vértice (`stratum_extremal_coefficients`). *Lean:* `stratumMean_le`, `coeff_le_min`.

### 6.2 Cota de cruce [DEM][LEAN]

**Proposición 7.1.** Supongamos que, condicionado a $U=u$: (i) la ley marginal de $C_A$ y la de $C_B$ no
dependen de la máscara; (ii) con refresco total ($m=0$), $C_A$ y $C_B$ son independientes. Entonces para toda
máscara $m$, $a_m(u)^2\le2p_0(u)$, y $R_{\rm het}\le\mathbb E_U\min\{1,\sqrt{2p_0(U)}\}\le\min\{1,\sqrt{2p_0}\}$.

*Demostración.* Sean $(A_1,B_1),(A_2,B_2)$ copias independientes de $(C_A,C_B)$ bajo $m$ dado $U=u$. Si
$B_1>A_1+\delta$ y $B_2>A_2+\delta$, entonces $B_1>A_2+\delta$ o $B_2>A_1+\delta$ (si no, sumando se obtiene
una contradicción). Por independencia y (i), $(A_2,B_1)$ tiene la ley producto de las marginales, que por (ii)
es la ley bajo $m=0$; luego $a_m(u)^2\le2p_0(u)$. Se integra en $U$ con Cauchy–Schwarz (Jensen). □
*Lean:* `crossing`, `crossing_sq`, `crossing_sqrt`, `mixture_bound` (versión finita; la identificación de la
ley producto con el refresco total es el paso de modelado que sigue).

**Las hipótesis se cumplen en el modelo de Coupled-Harm-BO** [DEM]. (i) Para $A$ es trivial. Para $B$: dada la
historia de $B$, la siguiente configuración $J_t$ no ha sido revelada a $B$; $X_{J_t}$ y $Z_{J_t}$ son
independientes de la historia de $B$ (que solo contiene valores de otras coordenadas y $U$) y tienen ley
$P_{J_t}$; luego la ley de la trayectoria de $B$ no depende de $m$. (ii) Con $m=0$, $B$ solo ve $Z$ y $U$, y $A$
solo $X$ y $U$.

Respuestas a las cinco preguntas obligatorias:

1. **Prioridad.** No hemos encontrado la desigualdad $\mathbb P_\pi(B>A+\delta)^2\le2\,\mathbb P_{\mu_A\otimes\mu_B}(B>A+\delta)$
   en la literatura consultada (búsquedas sobre precedencia estocástica, acoplamientos y cotas de Makarov; ver
   `literature/priority_audit.md`). Es una consecuencia elemental y **está dominada** por la cota aguda de
   Makarov (Makarov 1981; Frank, Nelsen y Schweizer 1987): para todo acoplamiento,
   $\mathbb P(B-A>\delta)\le M_\delta(F_A,F_B)\le\sqrt{2p_\perp}$ (comprobado en 300 pares aleatorios, y
   Makarov = PL exacto, `tests/test_bounds.py`). Riesgo de anticipación: **medio** (es folclore plausible).
2. **Optimalidad de $\sqrt2$** [DEM][ENUM]. Con probabilidad $p$, $A\sim U\{1..n\}$ y $B=A+\tfrac12$; con
   probabilidad $1-p$, $A=L$ grande y $B=-L$. Entonces el daño es $p$ y $p_0=p^2(n+1)/(2n)$, luego
   $p/\sqrt{2p_0}=\sqrt{n/(n+1)}\to1$. El supremo es $\min\{1,\sqrt{2p_0}\}$ y no se alcanza para $p_0<1/2$.
3. **Máscaras de refresco.** No mejorable en general: con la máscara de conservación total y costes funciones
   arbitrarias del campo leído, se realiza cualquier acoplamiento de leyes discretas con soporte fino, así que la
   sucesión anterior es realizable por árboles. En 300 mundos de árboles aleatorios el cociente
   $R_{\rm het}/\sqrt{2p_0}$ llegó a 0,926 (`results/exact/validation.json`).
4. **Curva diagonal.** $p_0=h(0)$ **es un punto de la curva escalar**. La curva sí mejora estrictamente las
   cotas marginales en algunos mundos (LP de `docs/IDENTIFICATION_PHASE2.md` §I.6–I.7: 12/233 árboles,
   2/17 mundos GP), pero nunca por debajo del supremo del conjunto identificado, que no es un punto.
5. **Makarov con marginales empíricas.** $R_{\rm het}\le\mathbb E_U[M_\delta(F_{A\mid U},F_{B\mid U})]$ porque
   cada máscara induce un acoplamiento de las marginales condicionales (invariantes). Variante incondicional
   válida: $R_{\rm het}\le M_\delta(F_A,F_B)\le\sqrt{2p_\perp}$ con $p_\perp$ el daño con prefijos independientes.
   La estimación por *plug-in* de Makarov no es válida con costes casi continuos (Coupled-Harm-BO, FASE1 §3).

**Utilidad práctica (exploratoria, datos ya usados).** En P1 de Coupled-Harm-BO, $\sqrt{2\hat h(0)}\le0{,}10$
solo en el 22–27 % de los datasets según el brazo (estimaciones puntuales con 200 episodios; con 0 daños en $n$
episodios la cota superior de Clopper–Pearson exige $n\gtrsim600$ para llegar a 0,005).

---

## 7. Cambio de medida por solapamiento efectivo

### 7.1 Definición precisa

Se ejecuta $A$ sobre $X$. Sea $S_A$ el conjunto compartido. **Requisito (conjunto de parada):** para cada $u$,
la pertenencia a $S_A$ y el valor de $C_A$ están determinados por los valores en las coordenadas de $S_A$,
leídas por un árbol de decisión que solo lee $S_A$. Reglas válidas: todas las lecturas de A (por defecto), o
todas salvo la última cuando $C_A$ no depende del valor observado en ella (coste *simple regret*). Una regla
dependiente de valores del tipo "$X_j$ es influyente en este camino" **no** es válida, ni siquiera como
superconjunto (contraejemplos exactos de la revisión adversarial: 3/8 frente a 1/2; 1/8 frente a 1/4; y
$L=5/16>a=1/4$ en el Teorema 6; test `test_non_stopping_shared_set_fails`). La propuesta $Q_\lambda$:
en la revelación influyente $t$ de $B$, si $J_t\in S_A$, $Y\sim\lambda\delta_{X_{J_t}}+(1-\lambda)P_{J_t}$; en
otro caso $Y\sim P_{J_t}$. Pesos locales en ranuras compartidas, con $x=X_{J_t}$, $\pi=P(x)$:
$$w(1;y)=\frac{\mathbf 1\{y=x\}}{\lambda+(1-\lambda)\pi},\qquad w(0;y)=\frac{P(y)}{\lambda\mathbf 1\{y=x\}+(1-\lambda)P(y)},$$
que con $\lambda=1/2$ y $P$ uniforme son los de §8.3 del prompt (`tests/test_importance.py`).

### 7.2 Teorema 5 [DEM][LEAN para información común fija, máscaras cronológicas y conjunto compartido por defecto, ver `docs/REUSE_PHASE3.md`][ENUM]

$a_m=\mathbb E_Q[D_\delta W_m]$ y $\mathbb E_Q[W_m]=1$ para toda máscara determinista $m$.

*Corrección (18-12-2026):* $\mathcal T_A$ denota aquí la traza **restringida a $S_A$** (valores solo en $S_A$; de las demás
lecturas de A, únicamente qué configuración fue). Con la traza completa la prueba falla si $S_A$ omite la última lectura.

*Demostración.* Sea $\mathcal G_0=\sigma(U,\mathcal T_A)$ (la traza de A, **no** el campo $X$ completo) y
$\mathcal G_t=\mathcal G_0\vee\sigma(Y_{J_1},\dots,Y_{J_t})$. $C_A$ es $\mathcal G_0$-medible y $C_B$ es función
de $U$ y de los $Y$ revelados, luego $D$ es $\mathcal G_q$-medible. $J_t$ es $\mathcal G_{t-1}$-medible y el
indicador $s_t=\mathbf 1\{J_t\in S_A\}$ también (predecible). Ley condicional de $Y_{J_t}$ dado $\mathcal G_{t-1}$:

* bajo $P_m$ con $s_t=1$: $\delta_{X_{J_t}}$ si $m_t=1$ y $P_{J_t}$ si $m_t=0$ ($X_{J_t}$ es
  $\mathcal G_0$-medible; $Z_{J_t}$ es independiente de $\mathcal G_{t-1}$);
* bajo $P_m$ con $s_t=0$: $P_{J_t}$ en ambos casos. Si $m_t=1$ el valor es $X_{J_t}$; el evento
  $\{\mathcal T_A=\tau\}$ es un cilindro sobre las coordenadas de $\tau$ (más, en su caso, coordenadas que A lee
  pero que no afectan a $C_A$, cuyo valor no aparece en $\mathcal G_0$; aquí se usa que $S_A$ es un conjunto
  de parada: el evento $\{J_t\notin S_A\}$ y $\mathcal G_0$ no dependen de $X_{J_t}$), y B no revisita, luego
  $X_{J_t}$ es independiente de $\mathcal G_{t-1}$ con ley $P_{J_t}$;
* bajo $Q$: la mezcla en ranuras compartidas y $P_{J_t}$ en las demás.

Como $P_m(\cdot\mid\mathcal G_{t-1})\ll Q(\cdot\mid\mathcal G_{t-1})$ y ambas medidas coinciden en
$\mathcal G_0$, la derivada de Radon–Nikodym en $\mathcal G_q$ es el producto de cocientes condicionales,
igual a $w_t(m_t)$ si $s_t=1$ y a 1 si $s_t=0$. Luego $\mathbb E_{P_m}[D]=\mathbb E_Q[DW_m]$. □

*Por qué no condicionar en $X$ completo.* Con $\sigma(X)$ en la filtración, en una ranura no compartida la ley
bajo $m_t=1$ sería $\delta_{X_{J_t}}$, distinta de $P_{J_t}$, y la cancelación fallaría.

*Lean:* `ImportanceIdentity.lean` (`change_of_measure`): identidad genérica de IS secuencial para historias
finitas con núcleos $P,Q$ arbitrarios dependientes de la historia y **parada opcional**. **No** está
formalizado el paso específico del modelo ("objetivo = propuesta fuera de las ranuras compartidas"), que es
justamente donde exige el conjunto de parada. *Enumeración:* 6.000 comprobaciones en 300 mundos aleatorios
(uniformes y no uniformes, $\lambda\in\{1/4,1/2,3/4\}$), 0 discrepancias.

*Relación con la literatura.* Es muestreo de importancia secuencial; la cancelación donde objetivo y propuesta
coinciden es estándar (per-decision IS). Lo específico es estructural: bajo el refresco, las leyes objetivo de
todas las máscaras **solo difieren en las revelaciones compartidas**, y los pesos marginalizan la moneda
latente (Rao–Blackwell: `coin_weight_second_moment`, V8). Difiere de *conditional importance sampling*
(Rowland et al. 2020; Liu, Bacon y Brunskill 2020), que condiciona en el retorno o en estadísticos; aquí no
hay retorno condicionado sino eliminación exacta de factores idénticos. Riesgo de anticipación de la
identidad: **alto**; del principio de dimensión efectiva aplicado a acoplamientos: **medio**.

### 7.3 Segundo momento [DEM][LEAN][ENUM]

**Proposición 9.1 (minimax de una revelación).** Para cualquier propuesta $Q$ con $Q(x)=p$:
$V_1=1/p$ y, por Cauchy–Schwarz fuera de $x$, $V_0\ge\pi^2/p+(1-\pi)^2/(1-p)$, con igualdad si $Q\propto P$
fuera de $x$. Entonces $\max(V_0,V_1)\ge2/(1+\pi)$, con igualdad **solo** en $Q=\tfrac12\delta_x+\tfrac12P$.
*Demostración.* Si $p\le(1+\pi)/2$, $V_1\ge2/(1+\pi)$. Si $p>(1+\pi)/2$:
$(1+\pi)[\pi^2(1-p)+(1-\pi)^2p]-2p(1-p)=2(p-\tfrac{1+\pi}{2})(p-\pi^2)\ge0$. En $p^*$, $V_0=V_1=2/(1+\pi)$.
Unicidad: $V_1$ es estrictamente decreciente y $V_0$ reducido estrictamente creciente en $[\pi,1)$. □
*Lean:* `LocalMinimax.lean` (`refresh_lower`, `minimax_lower`, `minimax_attained`, `lambda_star`).
Uniforme: $\pi=1/R$, $v_R=2R/(R+1)$. Continua: $v=2$.
Relación: $V=1+\chi^2(\text{objetivo}\,\|\,Q)$ y $\log V=D_2$ (Rényi de orden 2); $\lambda^*=1/2$ es el centro
de Chebyshev $\chi^2$ de $\{\delta_x,P\}$, con radio $(1-\pi)/(1+\pi)$. Es una **mezcla defensiva**
(Hesterberg 1995; Owen y Zhou 2000); no se reivindica el dispositivo.

**Teorema 9.1.** Si $M\le d$ $Q$-c.s. (solapamientos influyentes), $\mathbb E_Q[W_m^2]\le v_R^d$ para toda $m$
(no uniforme: $\le\prod$ de los $2/(1+P(X_{J_s}))$ en el peor camino $\le(2/(1+\pi_{\min}))^d$).
*Demostración.* Con $\lambda=1/2$, $\mathbb E_Q[w_t(m_t)^2\mid\mathcal G_{t-1}]=v(X_{J_t})$ si $s_t=1$ y 1 si
$s_t=0$, ambos predecibles. Luego $Z_t=W_{m,t}^2/\prod_{s\le t,s_s=1}v(X_{J_s})$ es martingala con $Z_0=1$, y
$\mathbb E_Q[W_m^2]=\mathbb E_Q[Z_q\prod v]\le v_R^d$. □ *Lean:* `OverlapMoments.lean` (`second_moment_le`,
`uniform_local_moments`); identidad de martingala comprobada exactamente (V4, 6.000 casos).

**La sustitución ingenua es falsa** [ENUM]. $\mathbb E_Q[W_m^2]=\mathbb E_{\tilde Q_m}[v^M]$ con
$d\tilde Q_m=Z_q\,dQ$, y la inclinación cambia la ley de $M$. Contraejemplo (C4): A y B ejecutan el mismo árbol
(leer 0; después 1 si el valor es 0, si no 2), $R=3$. Para las máscaras $(1,\cdot)$, $M=2$ siempre bajo el
objetivo y $\mathbb E_Q[W^2]=9/4=v^2>\mathbb E_Q[v^M]=25/12$. La cota $v^d$ es exacta aquí. Es el caso de
**sombreado**, el mecanismo empíricamente relevante en Coupled-Harm-BO.

### 7.4 Concentración [DEM]

Con $X_i=D_iW_{i,m}\in[0,2^d]$ y $\mathbb E X^2\le v_R^d$: Bernstein bilateral con
$L=q\log2+\log(2/\gamma)$ da el radio $\sqrt{2v_R^dL/n}+2\cdot2^dL/(3n)$ simultáneo en las $2^q$ máscaras
(constantes del prompt **correctas**; derivación en `concentration.py` y `test_concentration_radii`). La
simultaneidad sí es necesaria si se quieren **intervalos** para todas las máscaras (p. ej. para localizar la
máscara peligrosa).

**Mejora (objetivo 10.2 para la dirección de seguridad).** Para certificar $R_{\rm het}\le\alpha$ solo se
necesitan cotas **superiores** de $a_m$, que dependen de la cola inferior de la media de variables **no
negativas**. Maurer (2003): $\mathbb P(\bar X\le\mu-t)\le\exp(-nt^2/(2\mathbb EX^2))$ (prueba: $e^{-\lambda x}\le
1-\lambda x+\lambda^2x^2/2$ para $x\ge0$). **Corrección tras la revisión adversarial (hallazgo B):** no hace falta unión sobre máscaras. Sea
$m^*=\arg\max_ma_m$ (fija, desconocida). Con prob. $\ge1-\gamma$, $a_{m^*}\le\hat a_{m^*}+r$ con
$r=\sqrt{2v_R^d\log(1/\gamma)/n}$, y entonces
$$R_{\rm het}=a_{m^*}\le\hat a_{m^*}+r\le\max_m\hat a_m+r .$$
Basta $n=\lceil2v_R^d\log(1/\gamma)/\varepsilon^2\rceil$ para un radio $\varepsilon$; con $K$ variantes
preespecificadas (profundidades, anchos de caja) se usa $\log(K/\gamma)$. El radio no depende de $m$:
**compatible con la factorización** (una varianza empírica por máscara no lo sería). **Límite:** esto garantiza
**validez** (error de tipo I $\le\gamma$), no **precisión**: el exceso $\max_m\hat a_m-R_{\rm het}$ depende de la
cola superior, pesada (rango $2^d$); en la simulación del revisor ($D\equiv1$, $R=3$) supera $2\varepsilon$ para
$d\ge20$. La afirmación "el término $2^d/\varepsilon$ desaparece" vale solo para la validez. Para demostrar
*inseguridad* (cota inferior) se necesita el rango o estimadores robustos.

### 7.5 Truncamiento (Teorema 6) [DEM][LEAN parcial][ENUM]

$L^{(d)}_m=\mathbb E_Q[DW_m\mathbf 1\{M\le d\}]$, $U^{(d)}_m=L^{(d)}_m+\mathbb E_Q[W^{(d)}_m\mathbf 1\{M>d\}]$.
Entonces $L\le a_m\le U$ y $U-L=\mathbb P_m(M>d)$.
*Demostración.* $a_m=\mathbb E_{P_m}[D\mathbf 1\{M\le d\}]+\mathbb E_{P_m}[D\mathbf 1\{M>d\}]$. El primer término
es $L$ por el Teorema 5 aplicado a $D\mathbf 1\{M\le d\}$. El segundo está en $[0,\mathbb P_m(M>d)]$. Sea
$\tau$ el instante de la $(d+1)$-ésima consulta compartida, **antes** de revelar su valor (detectable porque
$s_t$ es predecible). $\{M>d\}=\{\tau\le q\}\in\mathcal G_{\tau-1}$ y en esa $\sigma$-álgebra detenida la
derivada es $W^{(d)}$; luego $\mathbb P_m(M>d)=\mathbb E_Q[W^{(d)}\mathbf 1\{M>d\}]$. □
*Lean:* `change_of_measure` con `stop` y `truncation_sandwich`; el encadenamiento completo (relación entre
procesos detenido y no detenido) se documenta aquí, no está formalizado. *Enumeración:* 22.800 casos (todas
las profundidades), 0 discrepancias. La probabilidad de exceso es **bajo la máscara objetivo** y puede diferir
de la de $Q$ (C4: bajo $(1,\cdot)$, $M=2$ c.s.).

**Certificado sin hipótesis sobre el solapamiento.** $\hat U_m=\frac1n\sum_iW^{(d)}_i[D_i\mathbf 1\{M_i\le d\}+
\mathbf 1\{M_i>d\}]\ge0$, con $\mathbb E\hat U^2\le v_R^d$ (martingala detenida). Por Maurer en la máscara fija
$m^*$, con prob. $\ge1-\gamma$: $R_{\rm het}\le\max_m\hat U_m+\sqrt{2v_R^d\log(1/\gamma)/n}$, y el sesgo de la
esperanza del certificado respecto de $\max_m U_m$ es a lo sumo $\max_m\mathbb P_m(M>d)$ (más el exceso
estadístico del máximo, no controlado). Selección de $d$: unión sobre una rejilla fija
$\{d_1,\dots,d_K\}$ con $\gamma/K$ cada una, o división de muestra. Nunca elegir $d$ a posteriori sin
corrección.

### 7.7 Certificación local en una caja alrededor de un nivel escalar [DEM][LEAN parcial][ENUM]

*Motivación:* en el piloto con datos reales (§12) el brazo de transferencia tiene $M\approx q$, y el certificado
sobre todo el cubo es vacío con miles de episodios. Pero la pregunta práctica suele ser si la conclusión escalar
resiste **heterogeneidad moderada** alrededor de un nivel $r$.

**Teorema 7.7.** Sea la propuesta $Q_r$ ($\lambda=r\in(0,1)$) y, para $\boldsymbol\rho\in[0,1]^q$, el peso
$W_{\boldsymbol\rho}=\prod_{t:s_t=1}[\rho_tw_t(1)+(1-\rho_t)w_t(0)]$. Entonces:
1. $\mathbb E_Q[DW_{\boldsymbol\rho}]=H(\boldsymbol\rho)$, y el estimador
   $\hat H(\boldsymbol\rho)=\frac1n\sum_iD_iW_{i,\boldsymbol\rho}$ es la extensión multiafín de los $\hat a_m$.
2. $\mathbb E_Q[w_t(\rho_t)^2\mid\mathcal G_{t-1}]=1+(\rho_t-r)^2\kappa(\pi,r)$ con
   $\kappa(\pi,r)=\frac{(1-\pi)^2}{r+(1-r)\pi}+\frac{1-\pi}{1-r}$, $\pi=P(X_{J_t})$; para $r=1/2$ y marginal
   uniforme en $R$ valores, $\kappa=4(R-1)/(R+1)\le4$. Por tanto, si $M\le d$, $\mathbb E_Q[W_{\boldsymbol\rho}^2]\le
   (1+\kappa\eta^2)^d$ para $\lvert\rho_t-r\rvert\le\eta$.
3. Con probabilidad $\ge1-\gamma$, para la caja $B_\eta=\prod_t[r-\eta,r+\eta]$:
   $$\sup_{\boldsymbol\rho\in B_\eta}H(\boldsymbol\rho)\le\max_{\boldsymbol\rho\in\mathrm{vert}(B_\eta)}\hat H(\boldsymbol\rho)+
   \sqrt{\frac{2(1+\kappa\eta^2)^d\,\log(1/\gamma)}{n}}.$$
   Si $\eta^2\le1/(\kappa d)$, el factor es $\le e$ y basta $n=O(\log(1/\gamma)/\varepsilon^2)$ para la
   validez: **sin dependencia exponencial en $d$** (ni en $q$).

*Demostración.* (1) En una ranura compartida la ley objetivo con moneda $\rho_t$ marginalizada es
$\rho_t\delta_x+(1-\rho_t)P$, cuyo cociente con $Q_r$ es $\rho_tw(1)+(1-\rho_t)w(0)$; el Teorema 5 se aplica
con estos núcleos. (2) Objetivo menos propuesta $=(\rho_t-r)(\delta_x-P)$, así que
$\sum_yT^2/Q=1+(\rho_t-r)^2\sum_y(\delta_x-P)^2/Q_r$, que vale $\kappa$ (`LocalMinimax.lean`,
`local_second_moment`, `kappa_half_uniform`); la cota sobre $\mathbb E_Q[W^2]$ es `second_moment_le`.
(3) $H$ es multiafín, luego su supremo en la caja se alcanza en los $2^q$ vértices de la caja (Teorema 2
generalizado); Maurer en el vértice maximizador fijo. El máximo de $\hat H$ en los vértices es del tipo suma de
productos no negativos y lo acota la ramificación certificada (§8.1). □

*Coherencia:* con $r=\eta=1/2$ (todo el cubo) el factor $1+\kappa/4=2R/(R+1)=v_R$: se recupera §7.3.
*Enumeración:* `test_local_box_identity_and_variance` (identidad y martingala exactas con $\lambda\in\{1/3,1/2,3/5\}$,
marginales no uniformes). *Interpretación:* el radio de heterogeneidad certificable a coste polinómico es
$\eta\asymp1/\sqrt{\kappa d}$; más allá, el coste crece como $(1+\kappa\eta^2)^d$. Conecta con la vía de
regularidad (§14 del prompt) sin necesidad de acotar influencias. Que $\eta\asymp d^{-1/2}$ sea también
**necesario** para estimadores de tipo IS es [CONJ].

### 7.6 Segundo ejemplo exacto (§12 del prompt) [ENUM]

Reproducido exactamente (`tests/test_examples.py::test_section12_trees`): $a=(1/3,5/27,1/3,4/27)$,
cotas truncadas $[8/27,11/27],[5/27,8/27],[7/27,10/27],[4/27,7/27]$, $\mathbb E_Q[W]=1$,
$\mathbb E_Q[W^2]=19/12$, $U-L=\mathbb P_m(M>1)=1/9$ para las cuatro máscaras; además la diagonal coincide con el
refresco por coordenada calculado por fuerza bruta.

---

## 8. Optimización combinatoria y complejidad

### 8.1 Ramificación y acotación certificada [DEM][LEAN][ENUM]

$U(m_S)=\sum_ic_i\prod_{t\in S}w_{it}(m_t)\prod_{t\notin S}\max(w_{it}(0),w_{it}(1))$ domina $F$ en todo el
subcubo (factores no negativos): `BranchBound.lean` (`objective_le_partialBound`, `completion_le`,
`partialBound_univ`). Implementación `branch_bound.py`: mejor-primero, incumbente voraz, orden por separación,
eliminación de filas con $D_i=0$; al interrumpirse devuelve $[\text{lower},\text{upper}]$ con upper = mayor cota
abierta (inflada $10^{-12}$ relativo por redondeo). 400 instancias frente a fuerza bruta: 0 discrepancias.

### 8.2 Dureza [DEM][ENUM]

1. **Suma arbitraria de productos**: NP-difícil (contiene MAX-CUT: $m_a(1-m_b)$ es producto de factores locales
   no negativos). [CONOCIDO, Boros–Hammer 2002]
2. **Estimador con pesos admisibles** (uniforme $R=3$) [CONOCIDO en lo esencial: posiforme cuadrática]: NP-difícil **incluso con $d=2$** ranuras compartidas
   por episodio. Por arista $(a,b)$, dos episodios con $D=1$ (coincidencia en $a$ y no en $b$, y al revés); por
   vértice, $\deg(v)$ episodios coincidentes de una ranura. Entonces
   $\hat H(m)=\text{const}+\kappa\cdot\mathrm{cut}(m)$, $\kappa>0$ (`hardness.maxcut_estimator_instance`).
3. **Riesgo poblacional de políticas adaptativas realizables** (DAG de decisión de tamaño polinómico, prefijo
   común que elige un artilugio, campos binarios uniformes): $a_m=\tfrac14+\mathrm{cut}(m)/(16|E|)$ para toda
   máscara cronológica (`hardness.maxcut_world`). Artilugio de arista: XOR, $a=(1-m_am_b)/4$; de vértice:
   $a=(1+m_v)/4$; los términos lineales se cancelan con pesos $1/(2|E|)$ y $\deg(v)/(4|E|)$. Solapamiento
   efectivo $d\le2$. Por tanto decidir $R_{\rm het}\ge\theta$ es NP-difícil.
4. **Optimizadores bayesianos reales**: abierto [CONJ].

Verificado exactamente en grafos aleatorios (C8). **Alcance (corregido tras la revisión adversarial):** la
dureza es para el cálculo exacto o con precisión $O(1/|E|)$; como $\mathrm{maxcut}\ge|E|/2$, en estas
instancias $R_{\rm het}\in[9/32,5/16]$ y la aproximación aditiva constante es trivial. Una separación
estadística/computacional a precisión constante requeriría dureza de aproximación (abierto [CONJ]). Sí se
mantiene que $d$ acotado no da por sí solo un algoritmo exacto polinómico y que la validez del certificado no se
pierde: basta una cota superior del máximo (ramificación interrumpida).

### 8.3 Pendiente

Eliminación de variables por árbol de unión con coste $O(n\,q\,2^{w+1})$ (§13.2): el estimador es aditivo en
episodios, así que el problema es MAP max-suma con factores $S_i$. Advertencia: con muchos episodios el grafo
primal tiende a ser completo; hay que medir $w$ antes de prometer ganancias.

---

## 8b. Piloto con datos reales (exploratorio)

Resumen en `docs/PILOT_OVERLAP.md`: en 12 datasets de P1 (3.000 episodios), $M$ mediano 9,2 de 11 para la
mezcla; el certificado global nunca baja de 0,10; el local (§7.7) certifica $\pm0{,}10$ alrededor de
$\rho=1/2$ en 10/12 (mezcla) y 8/12 (ICM), con umbral empírico $\eta\approx0{,}15$ frente al teórico
$1/\sqrt{\kappa d}\approx0{,}17$.

## 9. Modelos cronológico y espacial [ENUM]

Árboles aleatorios, semilla 16 (C5): misma diagonal (como implica el teorema JMLR), pero
$\max_{\text{crono}}a=11/32\ne5/16=\max_{\text{espacial}}a$. Ninguna familia de vértices contiene a la otra (una
máscara cronológica no puede depender de la configuración y una espacial no puede depender del instante). El
modelo con máscaras dependientes de la historia las contiene a ambas; su supremo es un problema de control
(posible conexión con transporte bicausal, Moulos 2020; incertidumbre no rectangular, Goyal y Grand-Clément
2023).

---

## 10. Errores, imprecisiones y matices de la propuesta (entregable 9)

Ver `docs/PROPOSAL_ERRATA.md` (lista completa con estado). Los más relevantes:

1. **§9.1**: la sustitución $\mathbb E[W^2]\le\mathbb E[v^M]$ es falsa (contraejemplo exacto, C4). El prompt lo
   sospechaba; ahora está refutado.
2. **§8.1–8.2**: "configuraciones observadas por A" debe ser "lecturas que pueden afectar a $C_A$" y debe
   condicionarse en la traza; con el campo completo la identidad falla.
3. **§9**: el minimax no es solo "local": es global sobre todas las propuestas de una revelación y vale para
   cualquier marginal ($V^*=2/(1+\pi)$). Pero el dispositivo (mezcla defensiva) es conocido.
4. **§10.2**: el término $2^d/\varepsilon$ sobra para la dirección de seguridad (Maurer).
5. **§13.2/§28**: la parametrización por $d$ no basta para eficiencia computacional (NP-difícil con $d=2$).
6. **§3.2**: el código original usa acoplamiento **espacial**; la equivalencia con el cronológico solo vale con
   $\rho$ común.
7. **§7.1**: la cota $\sqrt{2p_0}$ es correcta pero queda dominada por Makarov si se conocen las marginales;
   su interés es requerir un único escalar, que además es un punto de la curva escalar ($h(0)$).
8. Las citas `genui{...turn...}` del prompt no son referencias resolubles; se sustituyeron por referencias
   verificadas en `literature/`.

---

## 11. Plan matemático definitivo

**Teorema central propuesto (versión demostrada en este documento, tras la revisión adversarial):**
*Imposibilidad* (Teorema 3) + *Posibilidad estadística* (Teoremas 5, 6, 9.1 y Maurer en la máscara fija:
$n=O(v_R^d\log(1/\gamma)/\varepsilon^2)$ para un certificado superior **válido** sobre $[0,1]^q$, sin hipótesis de
solapamiento gracias al truncamiento; y $n=O(\log(1/\gamma)/\varepsilon^2)$ en cajas de semiancho
$\eta\lesssim1/\sqrt{\kappa d}$, §7.7) + *Dureza del cálculo exacto con $d$ acotado* (§8.2). La precisión del
certificado (no solo su validez) queda abierta.

**Pendientes por orden de prioridad:**
1. Cota inferior estadística: **resuelta para IS** (Teorema L1, `docs/COMPLEXITY_PHASE4.md`: $v^d$ es óptimo
   para cualquier propuesta por revelación, incluso adaptativa); para estimadores arbitrarios en la clase
   realizable sigue abierta [CONJ].
2. Algoritmo exacto por anchura de árbol: **hecho** (`complexity.ve_maximize`); $w=10$ en el piloto ($q=11$).
3. Cotas de realizabilidad más finas que $\sqrt{2h(0)}$ usando toda la curva (pregunta 4 de §6.2).
4. Estudio D: regenerar episodios del corpus (los resultados agregados de Coupled-Harm-BO no guardan trazas ni
   índices; ver `docs/ORIGINAL_RESEARCH_AUDIT.md`).
5. Formalizar el encadenamiento detenido/no detenido del Teorema 6, el paso "objetivo = propuesta fuera de
   las ranuras compartidas" (con la hipótesis de conjunto de parada) y la concentración.
6. Precisión del certificado: controlar la cola superior de $\max_m\hat a_m$ (estimadores robustos,
   división de muestra: elegir $\hat m$ con una mitad y certificar con la otra).
7. Dureza de aproximación a precisión constante (o algoritmo de aproximación).
