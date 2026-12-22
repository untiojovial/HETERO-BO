# Fase 3 — Reutilización: identidad exacta demostrada bajo adaptatividad

*16-12-2026. Criterio de la tabla GO/NO-GO (§24): "Identidad exacta demostrada bajo adaptatividad". Etiquetas
como en `docs/MATH_PHASE1_2.md`.*

---

## R.1 Teorema 5 formalizado desde el modelo de dos campos [DEM][LEAN, alcance limitado]

> *Precisión del 22-12-2026:* Lean cubre información común fija, máscaras cronológicas deterministas y conjunto
> compartido = todas las lecturas de A. No cubre el conjunto «todas menos la última» de los experimentos ni las
> máscaras espaciales, adaptativas o heterogéneas (demostradas y comprobadas por enumeración).

La revisión adversarial (POPPER, hallazgo D) señaló que Lean solo verificaba la identidad genérica de IS
secuencial, no el paso del modelo "objetivo = propuesta fuera de las ranuras compartidas", que es donde falla
una regla de conjunto compartido no de parada. Ese hueco queda cerrado:

| Pieza | Fichero / teorema | Contenido |
|---|---|---|
| Decisiones diferidas | `LazySampling.lean` · `lazy_sampling` | Un procedimiento adaptativo que lee coordenadas **nuevas** de un campo producto finito o emite valores ya determinados tiene la misma ley de registros que el proceso secuencial de núcleos ($\mu_k$ al leer, $\delta$ al emitir). Prueba por inducción con pesos de cilindro (`lazy_aux`, `mass_read`, `cons_fresh`). |
| Modelo de campos | `OverlapTheorem.lean` · `actM`, `state` | Campo $w:\iota\oplus\iota\to V$ ($X$ y $Z$, todos independientes con ley $P_j$); A lee $X$; B, en su $t$-ésima lectura de $J$, revela $X_J$ si $m_t$ y $Z_J$ si no. Registros = solo los valores revelados; configuración y fase se reconstruyen repitiendo las políticas. |
| Frescura | `actM_fresh` | Bajo "ninguna política relee", el procedimiento nunca relee una coordenada del campo. |
| Fidelidad | `run_invA`, `emit_is_reference` | Los registros de A son $X_j$; una conservación en una configuración ya leída por A revela exactamente $X_J$. |
| Núcleos | `kernel_eq_off_shared`, `kernel_shared` | Fuera de las lecturas compartidas, objetivo = propuesta (cociente 1); en ellas, objetivo $\mathbf 1\{v=x\}$ (conservar) o $P_J(v)$ (refrescar) y propuesta $\lambda\mathbf 1\{v=x\}+(1-\lambda)P_J(v)$: los pesos de §7.1. |
| **Teorema 5** | `overlap_change_of_measure` | Para toda máscara cronológica $m$, $\lambda\in(0,1)$ y toda función $D$ de los registros: $\sum_w\prod_k\mu_k(w_k)\,D(\text{ejecución})=\mathbb E_Q[D\,W_m]$. |

Hipótesis explícitas: catálogo y valores finitos; políticas deterministas dada la información común (que se
fija o se promedia fuera); sin relecturas; conjunto compartido = **todas** las lecturas de A (la regla por
defecto, que es un conjunto de parada). Todo depende solo de `propext`, `Classical.choice`, `Quot.sound`.

## R.2 Una muestra, todos los acoplamientos predecibles [DEM][ENUM]

La prueba solo usa que el núcleo objetivo en cada revelación sea $\delta_{X_J}$, $P_J$ o una mezcla, como
función **predecible** del pasado. Por tanto, las mismas trayectorias de la propuesta reponderan a:

1. máscaras cronológicas $m$ (Teorema 5);
2. máscaras **espaciales** (la decisión depende de la configuración $J$);
3. máscaras **adaptativas** $\nu(t,J,\text{historia de }B)$, cualquier regla predecible (contiene a las dos
   anteriores y al modelo heterogéneo más general de refresco);
4. monedas heterogéneas $\boldsymbol\rho$ (peso $\rho_tw(1)+(1-\rho_t)w(0)$, §7.7).

`src/heterobo/reuse.py`; `tests/test_reuse.py`: identidad exacta para todas las máscaras cronológicas, todas
las espaciales y reglas adaptativas aleatorias, con $\lambda\in\{1/3,1/2\}$, en mundos con prefijo y
marginales no uniformes; $\mathbb E_Q[W]=1$ en todos los casos.

*Consecuencia:* el supremo sobre máscaras adaptativas es un problema de control sobre el árbol de historias de
B (estimable con la misma muestra); queda como extensión (§9 de `MATH_PHASE1_2.md`).

## R.3 Ablaciones exactas (§21, puntos 1–3) — `results/exact/reuse_ablation.json`

120 mundos adaptativos aleatorios; se compara el peor segundo momento $\max_m\mathbb E_Q[DW_m^2]$ (lo que
controla el certificado) con el de la propuesta de referencia ($\lambda=1/2$, eliminación de ranuras no
compartidas, pesos marginalizados):

| Variante | Mediana del cociente | Rango | Peor que la referencia en |
|---|---:|---|---:|
| Sin eliminar ranuras no compartidas (mezcla en todas) | 1,76 | 1,14–2,96 | 100 % |
| Peso con la moneda latente (sin marginalizar) | 4,47 | 1,25–31,3 | 100 % |
| $\lambda=3/4$ | 1,87 | 1,00–3,33 | 67 % |
| $\lambda=1/4$ | 1,16 | 0,83–1,69 | 58 % |

**Sin reutilización** (estimar las $2^q$ máscaras por separado con la misma precisión): la reutilización es más
eficiente en 119/120 mundos, mediana ×3,1 (`reuse_efficiency`).

*Lectura.* Las dos piezas estructurales (eliminar lo no compartido y marginalizar la moneda) ayudan siempre.
$\lambda=1/2$ es minimax para $\max(V_0,V_1)$ (peor objetivo, sin $D$), pero **no** siempre óptimo para
$\mathbb E[DW^2]$: $\lambda=1/4$ no es peor en el 42 % de los mundos (y es mejor en algunos, hasta ×0,83). La elección de $\lambda$ adaptada al daño
es un ajuste fino abierto; $\lambda=1/2$ se mantiene por su garantía de peor caso.

## R.4 Validación con las políticas reales (exploratorio) — `results/pilot/unbiasedness_real.json`

3 datasets de P1 (mezcla de transferencia). Monte Carlo directo con el ejecutor cronológico congelado de la
fase 5 original (3.000 mundos base nuevos, monedas cronológicas reales) frente a la reponderación de los 3.000
episodios de la propuesta del piloto:

| Objetivo | Pesos | Resultado |
|---|---|---|
| 4 vectores $\boldsymbol\rho$ heterogéneos cerca de $1/2$ (0,4/0,6 alternos; 0,6; 0,4; 0,65/0,35) | acotados ($\le1{,}245^{11}\approx11$) | **Concordancia**: $\chi^2=6{,}5$ con 12 g.l., $\lvert z\rvert_{\max}=1{,}81$ |
| 4 vértices (todo conservar, alternada, …) | hasta $1{,}82^{M}$ | Estimaciones IS casi siempre por debajo (12/12 $z\ge0$, hasta 5,9) |

Los vértices no contradicen la insesgadez: para "todo conservar" ($a_m\approx0{,}003$, $M\approx10$) un camino
con peso no nulo pesa $\approx1{,}82^{10}\approx400$, así que el número esperado de caminos dañinos con peso no
nulo entre 3.000 es $\approx3000\cdot0{,}003/400\approx0{,}02$: el estimador vale 0 casi siempre y muy rara vez
$\approx0{,}13$. El error estándar empírico es entonces inútil y la prueba $z$ no es válida (cola pesada). Es la
misma conclusión del piloto: los vértices no son estimables con muestras realistas cuando $M\approx q$; las
cajas cerca de la diagonal sí.

## R.5 Decisión de la fase 3

**Criterio cumplido: GO.** La identidad es exacta bajo adaptatividad: demostrada, formalizada de extremo a
extremo, verificada por enumeración (Teorema 5, espaciales, adaptativas) y confirmada con políticas reales
donde la prueba estadística es válida. Matices que pasan a la fase 4 (complejidad): la ganancia depende de
$M$ y de $\lambda$; los vértices con $M\approx q$ son estadísticamente inaccesibles; la vía práctica es la
certificación local.

## R.6 Abierto

* Elegir $\lambda$ (o una propuesta por ranura) minimizando $\mathbb E[DW^2]$ de forma adaptativa sin perder
  validez (división de muestra).
* Supremo sobre máscaras adaptativas (control óptimo sobre el árbol de historias).
* Formalizar la versión con información común aleatoria (promedio exterior) y con reglas espaciales/adaptativas.
