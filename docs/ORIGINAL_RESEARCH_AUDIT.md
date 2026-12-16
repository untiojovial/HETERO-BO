# Auditoría de la investigación original (Coupled-Harm-BO, enviado a JMLR)

*Fuentes consultadas (solo lectura, nada modificado):*

| Fuente | Versión | Uso |
|---|---|---|
| `untiojovial/coupled-harm-bo` (público) | `10169685bab2016803e7d9d392508284608f9f17` (HEAD = revisión fijada) | Protocolos, código congelado, resultados, paquete `coupledharm` |
| `untiojovial/AXISBO-ML` (privado), rama `claude/zen-dijkstra-6p1ync` | `abe6f34` | Manuscrito JMLR (`coupling_paper/manuscript/jmlr/sections/*.tex`), historial |
| `AXISFORGE3D`, `PRISM-BO`, `NEW_BO_IDEA`, `BO_CHARGE_BATTERY` | HEAD por defecto (clon superficial) | Biblioteca AxisForgeBO original, convenciones Lean 4.19/Mathlib v4.19.0, metodología |

Huellas SHA-256 de los ficheros upstream que importamos: `reference/upstream_manifest.json`.
**No se ha confundido** el paquete reproducible público con el repositorio privado de desarrollo: todo lo que
HETERO-BO ejecuta procede del público (snapshot `reference/` byte-idéntico de `axisforge-bo` 0.2.0); del
privado solo se ha leído el manuscrito.

## 1. Qué está demostrado en el trabajo original

| Resultado (manuscrito JMLR) | Contenido | Estado en el original |
|---|---|---|
| Prop. placebo (§3.3) | El axioma placebo caracteriza el mundo compartido | Demostrado (apéndice A) |
| Prop. jerarquía (§3.4) | Medias invariantes; PoI robusta; daño con umbral sin protección | Demostrado |
| **Teorema de Bernstein (§4.1)** | $h(\rho)=\sum_k\binom qk\rho^k(1-\rho)^{q-k}a_k$, con $a_k$ = daño con un $k$-subconjunto uniforme de ranuras **cronológicas** conservadas; $q=T-p-1$ | Demostrado; la prueba ya sustituye monedas por configuración por **monedas cronológicas** |
| Prop. sensibilidad (§4.2) | $\lvert h(\rho)-h(0)\rvert\le\rho\beta$ con marginales (Efron–Stein) | Demostrado; informativo solo en el 9 % de casos reales |
| Prop. sombreado | $\lvert h-h_{AA}\rvert\le\varepsilon_B$ | Demostrado |
| Prop. canales disjuntos | $S_A\cap S_B=\emptyset$ fijos ⇒ $h$ constante | Demostrado |
| Prop. forma del placebo | Monótono y cóncavo ⇔ transitividad de $\lvert a-b\rvert\le\delta$ | Demostrado |
| Prop. banda (§5.1) | Banda simultánea de Bernstein con Clopper–Pearson por estrato + de Casteljau | Demostrado |
| Prop. techo de aceptación de mallas, dominancia LP, $n_{\min}$ | | Demostrado |
| Lema de M (fase 4, G8) | $\lvert h(\rho)-h(0)\rvert\le\mathbb E_0[1-(1-\rho)^M]$, $M$ = lecturas compartidas con observaciones distintas | Demostrado; **descartado como diagnóstico** por criterio preregistrado |

**Todo lo anterior es homogéneo (un único $\rho$).** El manuscrito no considera $\boldsymbol\rho\in[0,1]^q$, no
estudia la identificabilidad de la seguridad heterogénea, ni el cambio de medida entre máscaras, ni la
complejidad del máximo sobre vértices.

## 2. Hechos verificados en el código (relevantes para HETERO-BO)

1. **Acoplamiento espacial.** `study/episodes.py`: `eta = np.where(u < rho, xi, fresh)`, una uniforme por
   configuración común a todos los $\rho$; prefijo siempre conservado (`eta[prefix] = xi[prefix]`).
2. **$q$.** $T=15$, $p=3$ ⇒ $q=11$; $T=30$ ⇒ $q=26$ (`phase5c/band30.py`). El coste
   (`cost(indices, f)`) usa $f$ en las configuraciones elegidas, no la observación de la última consulta.
3. **Sin revisitas.** `a[selected] = -np.inf`.
4. **Estratos cronológicos.** `phase5/trees.py::run_chrono` y `phase5/episodes5.py` implementan la ranura $s$
   como la $s$-ésima revelación **nueva** de $B$; revisitas reutilizan el valor. Coincide con nuestro motor.
5. **Datos almacenados.** Los episodios de las fases 3, 5 y 5c guardan costes o diferencias $D$
   (redondeadas a $10^{-7}$), solapamientos agregados y el prefijo, **pero no las trayectorias, los índices de
   partición observados ni las máscaras**. El estimador de solapamiento necesita, por episodio, las
   coincidencias de índices en cada ranura compartida: **hay que regenerar episodios** con el código
   congelado (Estudio D). Las tablas $U[x,r]$ sí están (`results/confirmatory/tables/P1`, 157 ficheros), así
   que la regeneración no requiere descargar datos.
6. **Reutilización inmediata posible:** `study/common.py` (constantes, semillas), `study/episodes.py`
   (`Policies`, `cost`), `phase5c/policies5c.py` (UCB, πBO), tablas.

## 3. Evidencia empírica previa relevante para las hipótesis de HETERO-BO

| Evidencia (original) | Implicación para HETERO-BO |
|---|---|
| Cambios de decisión 16–19 %, casi solo en métodos que **sombrean** al local | La brecha heterogénea es plausible precisamente donde el solapamiento es alto |
| Solapamiento medio de consultas por brazo en P1: mezcla 0,985; ICM 0,5: 0,56; ICM 0,25: 0,61; ICM 0,1: 0,70 | Para la mezcla, $M\approx q$: el estimador por solapamiento apenas reduce la dimensión (ver §4) |
| Lema de M: $P(M>0)\approx0{,}99$–$1{,}00$, $\mathbb E_0M$ = 3,6–5,3 (de 11) | El solapamiento *discordante* es del orden de la mitad de $q$ |
| Con presupuesto 30, la banda a igual coste no aceptó nada | La certificación homogénea ya es cara con $q=26$; la heterogénea sin estructura lo es mucho más |
| $\hat h(0)$ mediana 0,025–0,035 en P1 (*nearest*) | La cota de cruce certifica 0,10 solo si $p_0\le0{,}005$: 22–27 % de datasets en estimación puntual (exploratorio) |

## 4. Consecuencia cuantitativa (cálculo propio, no del original)

Con $R=10$ particiones, $v_R=20/11\approx1{,}82$. Comparando el tamaño muestral del certificado por
solapamiento (Maurer, $2v_R^d L/\varepsilon^2$) con la estimación directa de las $2^q$ máscaras por
separado (Hoeffding, $2^q L/(2\varepsilon^2)$), el cociente es $4v_R^d/2^q$:

| $q$ | $d$ | $4v_R^d/2^q$ |
|---:|---:|---:|
| 11 | 11 | 1,4 (sin ganancia) |
| 11 | 6 | 0,07 |
| 26 | 26 | 0,34 |
| 26 | 8 | $7\cdot10^{-6}$ |

La ganancia exige $d\ll q$. Para el brazo de mezcla, que es el que produce los cambios de decisión, $d\approx q$.
Esto es un **riesgo central para H3/H4** y debe medirse en el piloto con trazas regeneradas.

## 5. Restricciones respetadas

* No se ha modificado ningún fichero, protocolo, resultado ni código congelado de `coupled-harm-bo`.
* HETERO-BO es un repositorio independiente; la reutilización está en `docs/REUSE_AND_OVERLAP.md`.
* Los datos de Coupled-Harm-BO son **de desarrollo** para HETERO-BO, nunca confirmatorios.
