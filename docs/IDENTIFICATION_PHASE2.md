# Fase 2 — Identificación: cotas válidas y límites de realizabilidad

*16-12-2026. Criterio de la tabla GO/NO-GO (§24): "Cotas válidas y límites de realizabilidad delimitados".
Etiquetas como en `docs/MATH_PHASE1_2.md`: [DEM] demostrado aquí; [LEAN] verificado en
`formal/HeteroBO/Identification.lean` (y ficheros citados); [ENUM] enumeración exacta; [CONJ] abierto;
[CONOCIDO] clásico.*

Notación: todo es condicional en la información común $U=u$ y se promedia después. $F_A,F_B$ son las leyes
de $C_A$ y $C_B$ (invariantes por máscara, Prop. 7.1); $p_0=a_{0\cdots0}$; $\mathrm{Mk}^{\pm}(F_A,F_B)$ son el
supremo y el ínfimo sobre acoplamientos de $\mathbb P(B-A>\delta)$ (Makarov).

---

## I.1 Qué significa "identificar" aquí

Llamamos **información escalar** a lo que revela un experimento homogéneo completo: la ley conjunta de
$(C_A,C_B)$ para todo $\rho\in[0,1]$ (y, por tanto, las marginales y la curva $h$ para todo $\delta$). El
**conjunto identificado** de $R_{\rm het}$ es el conjunto de valores de $R_{\rm het}$ en todos los mundos
realizables (pares de políticas adaptativas sobre campos independientes) con la misma información escalar.

**Principio [DEM].** Toda cota válida que sea función de la información escalar es $\ge$ el supremo del
conjunto identificado. En el par del §6 (Teorema 3) el conjunto identificado contiene $\{1/12,1/8\}$; todas las
cotas implementadas son idénticas en ambos mundos y $\ge1/8$ (`test_scalar_information_bounds_identical_in_section6_pair`).

---

## I.2 Una sola máscara: Makarov es agudo en la clase realizable

**Proposición I.2 [DEM][ENUM].** Para leyes $F_A,F_B$ con soporte finito y masas racionales y cualquier
$\delta$, existe un mundo realizable ($q=1$, sin prefijo) con esas marginales cuya máscara de conservación
total alcanza **exactamente** $\mathrm{Mk}^+$ (y otro que alcanza $\mathrm{Mk}^-$).

*Construcción.* Sea $\pi$ un acoplamiento extremal (voraz sobre la estructura umbral: $b$ es compatible con
todo $a<b-\delta$, conjuntos encajados; `realizability.extremal_coupling`). Sea $K$ el común denominador de
las masas de $\pi$, $X_0$ uniforme en $\{0,\dots,K-1\}$, partido en bloques de tamaño $K\pi(a,b)$. A lee $X_0$
y paga $a$ en su bloque; B lee $X_0$ en la ranura 0 y paga $b$. Con la ranura conservada,
$a_1=\sum\pi(a,b)\mathbf 1\{b>a+\delta\}$. □ Verificado exactamente en 300 pares aleatorios de marginales y en
`test_makarov_attained_by_realizable_world` (supremo e ínfimo).

**Corolario I.2 [DEM].** Dadas solo las marginales condicionales, la cota aguda es
$R_{\rm het}\le\mathbb E_U\,\mathrm{Mk}^+(F_{A\mid U},F_{B\mid U})$ (y la máscara más favorable
$\ge\mathbb E_U\,\mathrm{Mk}^-$).

**Consecuencia: toda desigualdad de una sola máscara está dominada por Makarov.** Las tres siguientes son
válidas **para cualquier acoplamiento** con esas marginales, luego no pueden mejorar a $\mathrm{Mk}^\pm$:

| Cota | Forma | Valor propio |
|---|---|---|
| Cruce (§7.1) | $a_m\le\sqrt{2p_0}$ | Solo necesita el escalar $p_0=h(0)$ |
| Cruce inverso (I.4) | $a_m\ge p_0-\tfrac12(1-\max(\tau_A,\tau_B))$ | Solo necesita $p_0$ y probabilidades de colisión |
| Covarianza ("espectral") | $\lvert a_m-p_0\rvert\le\beta=\sum_v\sqrt{p_v(1-p_v)r_v(1-r_v)}$ | Es la cota de sensibilidad del JMLR evaluada en el cubo |

*Observación sobre la cota espectral [DEM].* $a_m-p_0=\sum_v\mathrm{Cov}_m(\mathbf 1\{C_A=v\},\mathbf 1\{C_B>v+\delta\})$
para cualquier acoplamiento, y Cauchy–Schwarz da $\beta$. Por eso vale también en el modelo **cronológico
adaptativo** (0 violaciones en 1.200 casos), pero en el cubo no añade nada a Makarov; su interés en el JMLR era
la forma lineal $\rho\beta$ cerca de $\rho=0$.

---

## I.3 Identidad de intercambio (máscaras complementarias) [DEM][LEAN][ENUM]

**Proposición I.3.** Sean $A_1=C_A(X)$ y $A_2=C_A(Z)$ (dos copias independientes dado $U$) y $B$ el coste del
candidato bajo la máscara $m$ (referencia $X$, fresco $Z$). Entonces
$$a_m+a_{\bar m}=\mathbb P(B>A_1\wedge A_2+\delta)+\mathbb P(B>A_1\vee A_2+\delta).$$
*Demostración.* $(Z,X)$ tiene la ley de $(X,Z)$. Bajo la máscara complementaria $\bar m$ con referencia $Z$ y
fresco $X$, la ranura $t$ revela $Z$ si $\bar m_t=1$ (es decir $m_t=0$) y $X$ si $m_t=1$: los mismos valores que
bajo $m$ con $(X,Z)$; por inducción sobre las ranuras (adaptatividad) B sigue la misma trayectoria y tiene el
mismo coste, mientras A corre sobre $Z$. Luego $(A_2,B)$ tiene la ley de la máscara $\bar m$. La identidad
puntual $\mathbf 1\{b>a_1+\delta\}+\mathbf 1\{b>a_2+\delta\}=\mathbf 1\{b>a_1\wedge a_2+\delta\}+\mathbf 1\{b>a_1\vee a_2+\delta\}$
concluye. □ *Lean:* `swap_pointwise`, `swap_identity`. *Enumeración:* 1.200 casos + test con Hypothesis.

**Corolarios.** $a_m+a_{\bar m}\in[\mathrm{Mk}^-(F_\wedge,F_B)+\mathrm{Mk}^-(F_\vee,F_B),\ \mathrm{Mk}^+(F_\wedge,F_B)+\mathrm{Mk}^+(F_\vee,F_B)]$
con $F_\wedge,F_\vee$ las leyes del mínimo y máximo de dos copias; y $H(\boldsymbol\rho)+H(\mathbf 1-\boldsymbol\rho)$
está en el mismo intervalo. **Resultado honesto:** en los 280 mundos del estudio I.7 esta restricción nunca
mejoró la cota de una máscara ni el programa lineal (no fue activa).

## I.4 Cruce inverso [DEM][LEAN][ENUM]

Para copias independientes, si $B'>A+\delta$ entonces $A'>A$ o $B'>A'+\delta$; por tanto
$p_0\le\mathbb P(A'>A)+a_m=\tfrac12(1-\tau_A)+a_m$, y lo mismo con $\tau_B$. *Lean:* `reverse_crossing`.
Interpretación: si los mundos independientes producen mucho daño, **ningún** acoplamiento heterogéneo puede
hacerlo desaparecer (generaliza el $h_{AA}(0)\le1/2$ del placebo en el JMLR). Dominada por $\mathrm{Mk}^-$.

## I.5 Una restricción multi-máscara no implicada por Makarov [DEM][LEAN núcleo][ENUM]

**Proposición I.5 (asimetría, $q=2$, costes binarios, daño $\iff B=1\wedge A=0$).** Con $r=\mathbb P(B=1\mid u)$,
$$\lvert a_{10}-a_{01}\rvert\le r(1-r),$$
también con $B$ adaptativo, y la cota es aguda.
*Demostración.* Sea $\alpha(X)=\mathbb P(B=1\mid X)$ bajo la máscara $10$ y $\beta(X)$ bajo $01$. $\alpha$ depende
solo de $X_{J_0}$ (la ranura 1 es fresca); $\beta$ solo de los valores de $X$ en las configuraciones que la
ranura 1 puede visitar, todas distintas de $J_0$ (sin revisitas): $\alpha$ y $\beta$ son independientes y
$\mathbb E\alpha=\mathbb E\beta=r$. Entonces
$r-a_{10}+a_{01}=\mathbb E[\alpha\mathbf 1\{A=1\}]+\mathbb E[\beta\mathbf 1\{A=0\}]\ge\mathbb E[\min(\alpha,\beta)]\ge
\mathbb E[\alpha\beta]=r^2$ (pues $\min(x,y)\ge xy$ en $[0,1]$); simétricamente para $a_{01}-a_{10}$. □
*Lean:* `asymmetry_core` (el paso $\mathbb E[\alpha\mathbf 1\{A=1\}+\beta\mathbf 1\{A=0\}]\ge\mathbb E\alpha\,\mathbb E\beta$
para coordenadas independientes). *Enumeración:* 2.250 casos, 0 violaciones, **cociente máximo exactamente
1** (aguda).

## I.6 Programa lineal y su falta de agudeza

**Cota LP [DEM].** Variables $a_m(u)$; restricciones: $a_0(u)=p_0(u)$; $a_m(u)\in[\max(\mathrm{Mk}^-,\text{cruce
inverso}),\ \min(\mathrm{Mk}^+,\sqrt{2p_0})]$; pares complementarios en el intervalo de I.3; sumas por estrato
iguales a $\binom qk b_k$ (curva escalar). Su máximo es una cota superior válida de $R_{\rm het}$
(`realizability.lp_upper_bound_mixture`; por simetría de ranuras basta un representante por peso).

**No es aguda [DEM].** En la clase de información del §6 el LP vale $1/6$, y exige $a_{10}(u)=r=1/6$ y
$a_{01}(u)=0$ para ambos $u$, incompatible con I.5 ($a_{10}-a_{01}\le5/36$). Usando I.5:
$$\tfrac18\ \le\ \sup(\text{conjunto identificado del §6})\ \le\ \tfrac12\Big(\tfrac16+\tfrac5{36}\Big)=\tfrac{11}{72}\approx0{,}153<\tfrac16 .$$
Cerrar este intervalo es [CONJ].

## I.7 Estudio de tightness (`experiments/exact/identification_study.py`, `results/exact/identification.json`)

240 mundos de árboles aleatorios (regímenes de solapamiento, marginales, soportes y prefijos variados) y 40
micro-mundos GP (políticas archivadas). **Validez: 0 violaciones** de las cinco cotas.

| | Árboles (233 con $R_{\rm het}>0$) | GP (17 con $R_{\rm het}>0$) |
|---|---:|---:|
| Mediana de cota / $R_{\rm het}$: Prop. 4 · cruce · Makarov · LP | 2,03 · 2,30 · 1,40 · 1,40 | 2,30 · 2,87 · 1,29 · 1,13 |
| Makarov estrictamente mejor que Prop. 4 | 214 | 15 |
| LP estrictamente mejor que todas las cotas marginales y Prop. 4 | 12 | 2 |
| LP exacta ($=R_{\rm het}$) | 27 | 3 |
| Mundos realmente seguros a 0,10 / certificados por LP | 8 / 3 | 5 / 3 |

**Ablación** (los 12 árboles donde el LP mejora): la ganancia procede de combinar las **cotas inferiores por
máscara** con las sumas por estrato de la curva; quitando los pares de I.3 el LP no cambia; quitando las cotas
inferiores vuelve a Makarov.

## I.8 Datos reales (exploratorio; datos de Coupled-Harm-BO ya analizados)

`experiments/pilot/marginal_bounds_p1.py`: con los episodios de la fase 3 (P1, *nearest*, $\rho=0$, 200
episodios), las cotas incondicionales válidas para todo el cubo heterogéneo **no certifican nada**:

| Brazo | Makarov *plug-in* (mediana; $\le0{,}10$) | Makarov con bandas DKW, $\gamma=0{,}05$ | Cruce incondicional *plug-in* |
|---|---|---|---|
| Mezcla | 0,49; 7/157 | 0,69; **0/157** | 0,69; 0/157 |
| ICM 0,5 | 0,32; 28/157 | 0,53; **0/157** | 0,52; 6/157 |

Con costes casi continuos, las marginales dejan casi libre el acoplamiento. (Las versiones condicionales en el
prefijo serían más finas, pero el prefijo tiene demasiados valores para estimarlas.)

---

## I.9 Decisión de la fase 2

**Criterio cumplido.** Cotas válidas: todas demostradas, 0 violaciones exactas, núcleos en Lean. Límites
delimitados:

1. **Sin experimentos por máscara**, el mejor certificado posible a partir de marginales es Makarov, que es
   **agudo** en la clase realizable (I.2), y en datos reales es vacío (I.8). Añadir la curva escalar mejora
   en pocos casos (I.7) y nunca puede bajar del supremo del conjunto identificado, que no es un punto
   (Teorema 3).
2. **Las restricciones de realizabilidad genuinas son multi-máscara** (I.3, I.5). La de asimetría es aguda y
   demuestra que el LP natural no lo es; la caracterización exacta del conjunto identificado es un problema
   bilineal abierto.
3. Por tanto, **certificar seguridad heterogénea exige observar máscaras individuales**: la vía práctica es el
   certificado local de §7.7 (piloto: ±0,10 alrededor de $\rho=1/2$ en 10/12 datasets).

**GO** a la fase 3 (reutilización) con este mensaje; la fase 3 ya tiene su núcleo demostrado
(`docs/MATH_PHASE1_2.md` §7).

## I.10 Abierto

* Conjunto identificado exacto (problema bilineal $f(X)$, $g(X_m,Z_{\bar m})$); generalizar I.5 a $q>2$.
* Usar la ley escalar conjunta para todos los $\delta$ a la vez (no solo la curva de un $\delta$).
* Estimación con prefijo de muchos valores: versiones condicionales con bandas uniformes.
