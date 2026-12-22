---
title: "HETERO-BO — Informe para defender el artículo sin ayuda de la IA"
subtitle: "Intuición, demostraciones completas, ejemplos, casos límite, antecedentes, experimentos y preguntas difíciles"
date: "18-12-2026"
---

# Cómo usar este informe

Cada sección corresponde a un resultado del artículo (`paper/main.tex`). Para cada uno: **qué dice**, **por qué
es verdad** (demostración completa, con todos los pasos), **un ejemplo con números**, **hipótesis y casos
límite**, **qué se sabía antes**, y **preguntas que hará un revisor** con la respuesta. Al final: lectura de los
experimentos y limitaciones abiertas.

Etiquetas: **[DEM]** demostrado; **[LEAN]** verificado en Lean 4 (`formal/HeteroBO`); **[ENUM]** comprobado por
enumeración exacta con fracciones; **[CONJ]** abierto; **[CONOCIDO]** no es nuestro.

**Regla de oro para defenderlo:** el artículo reivindica una *teoría* (qué se puede y qué no se puede certificar
cuando la compartición de aleatoriedad es heterogénea) y una *confirmación empírica de robustez*. No reivindica un
optimizador nuevo, ni la identidad de muestreo de importancia, ni la mezcla defensiva, ni la desigualdad de
Maurer: eso es conocido y se cita.

---

# 1. El modelo en una página

* Hay un catálogo finito de configuraciones. Dos campos aleatorios independientes: $X$ (el de **referencia**,
  el que ve $A$) y $Z$ (el **fresco**). Coordenadas independientes, la $j$ con ley $P_j$.
* $U$: lo que ambos comparten siempre (diseño inicial y sus observaciones, semillas comunes).
* $A$ (la referencia, p. ej. GP-EI) lee valores de $X$. Su **traza** (qué leyó y qué vio) fija su coste $C_A$.
* $B$ (el candidato, p. ej. transferencia) en su $t$-ésima revelación nueva elige $J_t$ y ve $X_{J_t}$ si la
  moneda $M_t=1$ ("conservar": reutiliza el valor de referencia) o $Z_{J_t}$ si $M_t=0$ ("refrescar").
* Daño: $D=\mathbf 1\{C_B-C_A>\delta\}$. Riesgo: $H(\boldsymbol\rho)=P(D=1)$ cuando $M_t\sim\mathrm{Ber}(\rho_t)$.
* **Escalar** = todas las $\rho_t$ iguales (lo del artículo de JMLR). **Heterogéneo** = cada revelación con su
  $\rho_t$.
* $a_m$ = riesgo cuando la máscara $m\in\{0,1\}^q$ se fija por intervención.
* $q=11$ en el estudio original: presupuesto 15, prefijo 3, y la última evaluación no cuenta porque el coste
  (regret simple medio) depende de qué configuración se elige, no del valor que se observa en ella.

**Intuición de por qué importa:** el artículo de JMLR certifica $h(\rho)=H(\rho,\dots,\rho)$, la **diagonal**
del cubo. Este artículo pregunta qué pasa fuera de la diagonal.

---

# 2. Lema 1: representación multiafín y vértices [DEM][LEAN][CONOCIDO]

**Enunciado.** $H(\boldsymbol\rho)=\sum_m a_m\prod_t\rho_t^{m_t}(1-\rho_t)^{1-m_t}$. Por tanto
$R_{\mathrm{het}}=\sup H=\max_m a_m$, y en cualquier caja los extremos están en los vértices de la caja. La diagonal es
$h(\rho)=\sum_k\binom qk\rho^k(1-\rho)^{q-k}b_k$ con $b_k$ = media de los $a_m$ con $|m|=k$.

**Demostración.** Las monedas son independientes de todo lo demás. Condicionando en $M=m$, la probabilidad de
daño es $a_m$; la probabilidad de $M=m$ es el producto. Ley de la probabilidad total. Como $H$ es afín en cada
coordenada (fijadas las demás, es $\alpha+\beta\rho_t$), su máximo en un intervalo está en un extremo; aplicándolo
coordenada a coordenada se llega a un vértice. Agrupando máscaras por número de unos sale la forma de Bernstein. □

**Ejemplo.** $q=2$, $a=(a_{00},a_{01},a_{10},a_{11})=(1/12,1/24,1/8,1/12)$:
$H=\frac1{12}+\frac{\rho_1-\rho_2}{24}$. En la diagonal $\rho_1=\rho_2$: $h\equiv1/12$. Máximo en el vértice
$(1,0)$: $1/8$.

**Cuántas cosas pierde la diagonal.** La diagonal ve $q+1$ números ($b_0..b_q$); el riesgo heterogéneo depende de
$2^q$ números. El núcleo tiene dimensión $2^q-q-1$ (2.036 para $q=11$; 67 millones para $q=26$).

**Antecedentes.** Rosenberg (1972) y Boros–Hammer (2002) para los vértices. La fórmula "la diagonal solo ve las
medias por estrato" es la **firma** de fiabilidad de sistemas (Samaniego 1985, Boland 2001); Marichal, Mathonet y
Waldhauser (2011, Teorema 4) prueban que esa representación vale para todo sistema coherente **si y solo si** los
estados son intercambiables. **No lo reivindicamos.**

**Pregunta difícil:** *"Esto es un ejercicio de primero."* — Sí, y así lo presenta el artículo (lema atribuido).
La aportación no es el lema, sino demostrar que la pérdida de información **ocurre con optimizadores reales** y con
la **misma ley conjunta** (siguiente sección).

---

# 3. Teorema 2: no identificabilidad [DEM][LEAN núcleo][ENUM]

**Enunciado.** Hay dos comparaciones realizables con **la misma ley conjunta de $(C_A,C_B)$ para todo nivel
escalar $\rho$**, pero con $R_{\mathrm{het}}=1/8$ en una y $1/12$ en la otra. Si $\alpha\in[1/12,1/8)$, toda regla
(incluso aleatorizada) que decida "seguro" a partir de experimentos escalares se equivoca con probabilidad
$\ge1/2$ en uno de los dos mundos.

**Construcción.** $X_1,X_2,Z_1,Z_2$ uniformes en $\{0,..,5\}$; $U\sim\mathrm{Ber}(1/2)$ compartido; ambos leen las
coordenadas 1 y 2 en ese orden.

* Mundo 1: $C_A=\mathbf 1\{X_{1+U}\ge3\}$, $C_B=\mathbf 1\{Y_{1+U}=3U\}$.
* Mundo 2: igual salvo $C_B=\mathbf 1\{Y_{2-U}=3U\}$ ($B$ puntúa la coordenada que $A$ **no** mira).

**Demostración paso a paso (Mundo 1).** Daño $=\{C_B=1, C_A=0\}$.

* $U=0$: daño $\iff Y_1=0$ y $X_1<3$. Si se conserva ($Y_1=X_1$): $P(X_1=0)=1/6$ (y entonces $X_1<3$).
  Si se refresca: $P(Z_1=0)P(X_1<3)=\frac16\cdot\frac12=\frac1{12}$. Con moneda $\rho_1$:
  $\frac{\rho_1}6+\frac{1-\rho_1}{12}=\frac1{12}+\frac{\rho_1}{12}$.
* $U=1$: daño $\iff Y_2=3$ y $X_2<3$. Si se conserva, $Y_2=X_2$ no puede ser 3 y $<3$ a la vez: 0. Si se
  refresca: $\frac16\cdot\frac12=\frac1{12}$. Con moneda: $\frac1{12}-\frac{\rho_2}{12}$.
* Promedio: $H=\frac1{12}+\frac{\rho_1-\rho_2}{24}$; $\max=\frac1{12}+\frac1{24}=\frac18$ en $(1,0)$.

**Mundo 2.** $C_B$ lee la otra coordenada, independiente de la que fija $C_A$; la moneda no cambia nada:
$a_m\equiv\frac16\cdot\frac12=\frac1{12}$.

**Misma ley conjunta.** Bajo $\rho\mathbf 1$, la ley de $(C_A,C_B)$ es
$\sum_m\rho^{|m|}(1-\rho)^{2-|m|}\mathcal L_m$: un polinomio de grado $\le2$ en $\rho$. Dos polinomios de grado
$\le2$ que coinciden en 3 puntos son iguales; la enumeración exacta lo comprueba en 5. En ambos:
$P(C_A=0)=1/2$, $P(C_B=1)=1/6$, $P(C_A=0,C_B=1)=1/12$ para todo $\rho$.

**Decisión.** La regla ve lo mismo en los dos mundos. Si acepta con probabilidad $p$: error $p$ en el Mundo 1
(inseguro) y $1-p$ en el 2 (seguro); $\max(p,1-p)\ge1/2$. □

**Versiones más fuertes.** Sin prefijo aleatorio (campos de 3 valores): $a=(2/9, 8/27, 4/27, 2/9)$ frente a
$a\equiv2/9$; y una versión que cruza $\alpha=0{,}10$: $h\equiv4/45\approx0{,}089$ en ambos y
$R_{\mathrm{het}}=16/135\approx0{,}119$ frente a $4/45$. Con dos valores no existe (búsqueda exhaustiva).

**Casos límite.** Si la heterogeneidad es por **bloques** conocidos y se experimenta por bloques, se recupera la
identificación dentro del modelo por bloques (análogo a la firma por tipos de Coolen y Coolen-Maturi).
Si $q=1$ no hay nada que identificar ($H$ es la diagonal).

**Con optimizadores bayesianos reales.** En 120 micro-mundos con GP-EI y la mezcla de transferencia archivadas,
la brecha $R_{\mathrm{het}}>R_{\mathrm{hom}}$ aparece en 6 (5 %), máximo 0,0154, y ningún cambio a 0,10.

**Antecedentes.** Kallus (2022, Teoremas 1–3): el daño no se identifica con marginales (datos factuales, sin
acoplamiento diseñado). Aquí el acoplamiento **lo elige el experimentador** y se observa **toda** la familia
escalar, y aun así no se identifica el riesgo heterogéneo.

**Preguntas difíciles.**

1. *"El ejemplo es artificial."* — Sí, es mínimo a propósito (políticas de árbol de decisión, no optimizadores BO):
   prueba que la imposibilidad es lógica. Con políticas BO reales solo se muestra que $R_{\mathrm{het}}>R_{\mathrm{hom}}$ ocurre
   (6 de 120 micro-mundos; 88 de ellos tienen coeficientes constantes); **no** se tiene un par BO con ley conjunta
   idéntica. El estudio confirmatorio no permite decir cuánto importa en la práctica (H2 no tenía potencia).
2. *"¿Por qué no basta con la curva para cada $\delta$?"* — Porque la ley conjunta completa es idéntica: incluye
   todas las curvas para todo $\delta$, medias, marginales y PoI.
3. *"¿Y si el experimentador hace experimentos heterogéneos?"* — Ni siquiera hace falta: el teorema es sobre la
   información de **costes** que publican los estudios escalares. Si se registra $U$, los dos mundos ya difieren
   (en $\rho=1$, $P(U=0,C_A=0,C_B=1)$ vale $1/12$ frente a $1/24$); y si se registran las trazas, un experimento escalar
   con $\rho\in(0,1)$ tiene la ley de la propuesta $Q_\rho$ y el Teorema 9 identifica todos los $a_m$. **Esta es la
   lectura correcta y la que hay que defender:** los resúmenes de costes no bastan; las mismas simulaciones con
   trazas registradas sí. (Corrección tras la revisión interna; antes el artículo decía "ningún procedimiento
   basado en experimentos escalares", lo cual era falso.)

---

# 4. Lo que identifican las marginales y la curva [DEM][LEAN núcleos][ENUM]

## 4.1 Invariancia de las marginales (Lema S1)

**Enunciado.** Dado $U$, la ley de $C_A$ y la de $C_B$ no dependen de la máscara; con todo refrescado son
independientes. **Por qué:** cuando $B$ va a leer $J_t$, ni $X_{J_t}$ ni $Z_{J_t}$ aparecen en su historia (no
relee) y ambos tienen ley $P_{J_t}$: $B$ no puede notar si conserva o refresca. **Consecuencia:** la máscara solo
cambia la **dependencia** entre $C_A$ y $C_B$, no las marginales. Es exactamente un problema de acoplamientos.

## 4.2 Makarov es agudo en la clase realizable (Prop. 4)

**Enunciado.** Dadas solo las marginales, la mejor cota posible es la de Makarov, $\mathrm{Mk}^+$, y existe una
comparación **realizable** que la alcanza.

**Construcción.** Tome el acoplamiento extremal $\pi$ (masas racionales), un denominador común $K$, $X_0$ uniforme
en $\{0..K-1\}$ partido en bloques de tamaño $K\pi(a,b)$. $A$ lee $X_0$ y paga $a$ en su bloque; $B$ lee $X_0$ en la
ranura 1 y paga $b$. Conservando, la ley conjunta es $\pi$. □

**Consecuencia:** cualquier desigualdad que restrinja una máscara cada vez (la de cruce, la espectral del JMLR, la
de cruce inverso) está dominada por Makarov. Para mejorar hay que mirar **varias máscaras a la vez**.

## 4.3 Cota de cruce (Prop. 5)

**Enunciado.** $a_m^2\le2p_0$ con $p_0$ el daño con mundos independientes, así que
$R_{\mathrm{het}}\le\sqrt{2p_0}$; $\sqrt2$ es óptimo.

**Demostración.** Dos copias independientes $(A_1,B_1),(A_2,B_2)$ bajo $m$. Si $B_1>A_1+\delta$ y $B_2>A_2+\delta$
y además $B_1\le A_2+\delta$ y $B_2\le A_1+\delta$, sumando: $B_1+B_2>A_1+A_2+2\delta\ge B_2+B_1$, absurdo. Luego
$P(\text{ambos dañan})=a_m^2\le P(B_1>A_2+\delta)+P(B_2>A_1+\delta)$. $(A_2,B_1)$ son de copias distintas, luego
independientes con las marginales de siempre: su ley es la de $m=\mathbf 0$, y cada término vale $p_0$. □

**Optimalidad:** con prob. $p$, $A$ uniforme en $\{1..n\}$ y $B=A+\frac12$; con prob. $1-p$, $A=L$ grande,
$B=-L$. Daño $p$; $p_0=p^2\frac{n+1}{2n}$; cociente $\sqrt{n/(n+1)}\to1$.

**Ejemplo numérico:** para certificar 0,10 hace falta $p_0\le0{,}005$. En los datos reales casi nunca pasa.

**Pregunta:** *"Si Makarov domina, ¿para qué la cota de cruce?"* — Solo necesita un número, $p_0=h(0)$, que ya está
en la curva escalar. Es una curiosidad útil, no una contribución central; el artículo lo dice.

## 4.4 Restricciones multi-máscara

**Intercambio (Prop. 6).** $a_m+a_{\bar m}=P(B>A_1\wedge A_2+\delta)+P(B>A_1\vee A_2+\delta)$ con $A_1=C_A(X)$,
$A_2=C_A(Z)$. *Prueba:* intercambiar los papeles de $X$ y $Z$ (misma ley) convierte la máscara $m$ en
$\bar m$ sin cambiar lo que ve $B$; luego $(A_2,B)$ tiene la ley de $\bar m$. Para números,
$\mathbf 1\{b>a_1+\delta\}+\mathbf 1\{b>a_2+\delta\}=\mathbf 1\{b>\min+\delta\}+\mathbf 1\{b>\max+\delta\}$. □

**Asimetría (Prop. 7).** $q=2$, costes binarios, daño $\{B=1,A=0\}$, $r=P(B=1)$: $|a_{10}-a_{01}|\le r(1-r)$.
*Prueba:* $\alpha(X)=P(B=1\mid X)$ bajo $10$ depende solo de $X_{J_1}$; $\beta(X)$ bajo $01$ solo de coordenadas
distintas de $J_1$ (no relee). Independientes, media $r$. Entonces
$r-a_{10}+a_{01}=E[\alpha\mathbf 1_{A=1}]+E[\beta\mathbf 1_{A=0}]\ge E[\min(\alpha,\beta)]\ge E[\alpha\beta]=r^2$. □
Es aguda (cociente máximo exactamente 1 en 2.250 casos).

## 4.5 El programa lineal no es agudo

Juntando todo (Makarov por máscara, intercambio, sumas por estrato de la curva) sale un LP válido. En la clase del
Teorema 2 vale $1/6$, pero exige $a_{10}=1/6$, $a_{01}=0$, que viola la asimetría ($\le5/36$). Por tanto el supremo
verdadero está en $[1/8,11/72]$ y el LP no es agudo. Cerrar ese intervalo es [CONJ].

**Mensaje de la sección:** sin observar máscaras individuales no se puede certificar casi nada (en datos reales,
Makarov con bandas DKW: 0/157 datasets). De ahí la sección siguiente.

---

# 5. Una muestra para todas las máscaras

## 5.1 Teorema 9: cambio de medida [DEM][LEAN, alcance limitado][ENUM]

**Idea.** En vez de simular cada máscara, se simula una vez con una **propuesta** $Q$: en cada revelación
compartida (configuración que $A$ ya leyó), $B$ ve el valor de referencia con prob. $\lambda$ y uno fresco con prob.
$1-\lambda$. Luego se reponderan los episodios: $a_m=E_Q[DW_m]$.

**Pesos** (con $x$ el valor de referencia y $\pi=P(x)$):
$w(1;y)=\frac{\mathbf 1\{y=x\}}{\lambda+(1-\lambda)\pi}$ y $w(0;y)=\frac{P(y)}{\lambda\mathbf 1\{y=x\}+(1-\lambda)P(y)}$.
Con $\lambda=1/2$ y $P$ uniforme en $R$ valores: coincidencia $w(1)=\frac{2R}{R+1}$, $w(0)=\frac2{R+1}$; sin
coincidencia $w(1)=0$, $w(0)=2$.

**Demostración.** Se condiciona en la **traza** de $A$ (no en todo $X$). En cada paso, la ley condicional del valor
que ve $B$:

* en ranura compartida: objetivo $\delta_x$ (conservar) o $P$ (refrescar); propuesta, la mezcla;
* en ranura no compartida: objetivo $P$ en **ambos** casos (si conserva, ve $X_{J_t}$, que $A$ no leyó, luego es
  independiente de todo lo anterior con ley $P$); propuesta $P$. Cociente 1.

El cociente de verosimilitudes de toda la trayectoria es el producto de cocientes paso a paso, es decir $W_m$. □

**Las dos condiciones que no se pueden quitar.**

1. *Condicionar en la traza, no en $X$:* si se condicionara en todo $X$, en una ranura no compartida conservar
   daría $\delta_{X_J}\neq P$ y la cancelación fallaría.
2. *Conjunto compartido de parada:* la pertenencia y $C_A$ deben depender solo de los valores del conjunto. Una
   regla tipo "$X_j$ influye en $C_A$ en este camino" depende de valores de fuera y **sesga** el resultado. Ejemplo:
   $C_A=X_0X_1$, $C_B=Y_0\oplus Y_1$ binarios: $a_{11}=1/2$ pero el estimador da $3/8$ (¡subestima: un certificado
   sería falso!). $E_Q[W]=1$ sigue valiendo, así que la comprobación de normalización no lo detecta.

**Corrección de la demostración (revisión interna, M6).** Hay que condicionar en la traza **restringida al
conjunto compartido** (valores en $S_A$; de las demás lecturas de $A$ solo qué configuración fue). Si se condiciona en
la traza completa y $S_A$ = "todas menos la última" (lo que usan los experimentos), al conservar en la última
configuración de $A$ la ley condicional sería $\delta$ y no $P$, y la cancelación fallaría. Con la traza restringida
todo funciona porque $C_A$ no depende del último valor.

**Lean.** Formalizado (no "de extremo a extremo" en sentido amplio) para el conjunto por defecto (todas las lecturas de $A$), máscaras
cronológicas y $U$ fijo: lema de decisiones diferidas (`lazy_sampling`), modelo de dos campos, frescura de
lecturas, núcleos, y el teorema `overlap_change_of_measure`.

**Antecedentes.** Es muestreo de importancia secuencial (Rowland et al. 2020, Prop. 3.1 y 4.2; Liu et al. 2020).
Lo nuestro: que bajo refresco **todas las máscaras difieren solo en las revelaciones compartidas**, el peso con la
moneda **marginalizada** y la condición exacta (conjunto de parada) con su contraejemplo.

**Preguntas difíciles.**

1. *"Es IS de manual."* — La identidad sí; el artículo lo dice. La contribución es estructural (qué se cancela, por
   qué, y cuándo falla) y está verificada formalmente.
2. *"¿Y si $B$ relee?"* — Una relectura devuelve la primera realización y no gasta moneda; el modelo lo incluye.
3. *"¿Y las máscaras espaciales o adaptativas?"* — Valen igual: solo hace falta que la decisión de conservar sea
   predecible (conocida antes de ver el valor). Comprobado exactamente; no está en Lean.

## 5.2 Teorema 10: segundo momento $v^d$ y minimax [DEM][LEAN][ENUM]

**Enunciado (corregido).** Con $\lambda=1/2$ y como mucho $d$ revelaciones compartidas: $E_Q[W_m^2/\prod v_s]=1$, luego
$E_Q[W_m^2]\le v_{\max}^d$ con (la versión anterior escribía "$\le\prod v$", que compara un número con una cantidad
aleatoria y es falsa camino a camino: en el ejemplo de sombreado $9/4$ frente a $3/2$)
$v=2/(1+\pi)$ ($v_R=2R/(R+1)$ uniforme). Y $\lambda=1/2$ es la **única** propuesta que minimiza
$\max(E[w(0)^2],E[w(1)^2])$ entre **todas** las propuestas de una revelación, con valor $2/(1+\pi)$.

**Demostración del minimax.** Propuesta con masa $p$ en $x$. $V_1=E[w(1)^2]=\frac1{p^2}\cdot p=\frac1p$. Para $V_0$,
Cauchy–Schwarz fuera de $x$: $V_0\ge\frac{\pi^2}p+\frac{(1-\pi)^2}{1-p}$. Si $p\le\frac{1+\pi}2$, $V_1\ge\frac2{1+\pi}$.
Si $p>\frac{1+\pi}2$: $(1+\pi)[\pi^2(1-p)+(1-\pi)^2p]-2p(1-p)=2(p-\frac{1+\pi}2)(p-\pi^2)\ge0$, es decir
$V_0\ge\frac2{1+\pi}$. En $p=\frac{1+\pi}2$ (mezcla 1/2) ambos valen $\frac2{1+\pi}$. □

**Demostración de $v^d$.** $E_Q[w_t(m_t)^2\mid\text{pasado}]=v(X_{J_t})$ en ranura compartida y 1 fuera; ambos se
conocen antes de revelar el valor. Entonces $W_{m,t}^2/\prod_{s\le t}v_s$ es una martingala con valor inicial 1, y
$E[W_m^2]=E[Z_q\prod v]\le v^d$. □

**Ejemplo.** $R=10$: $v=20/11\approx1{,}82$. Con $d=11$: $v^{11}\approx720$. Para radio $\varepsilon=0{,}05$ y
$\gamma=0{,}05$: $n=2\cdot720\cdot\log20/0{,}0025\approx1{,}7$ millones de episodios. Por eso el certificado global no
es práctico en los datos reales.

**Error frecuente que el artículo refuta.** "$E[W^2]\le E_Q[v^M]$" es **falso**: $A$ y $B$ ejecutan el mismo árbol;
bajo las máscaras $(1,\cdot)$ siempre $M=2$, pero bajo la propuesta no; resulta $E[W^2]=9/4>25/12=E_Q[v^M]$. La
inclinación por $W^2$ cambia la ley de $M$ ("sombreado").

**Antecedentes.** $E_Q[W^2]=\exp(D_2)$ (Cortes et al. 2010; Metelli et al. 2018). La versión producto sobre un
horizonte: Metelli et al. Prop. E.1 y Liu et al. Lema 4; y que **solo cuentan los pasos que difieren** está en Guo et
al. (2017, Corolario 2). **No es nuestro**: es técnica conocida aplicada a este marco. La mezcla defensiva es de Hesterberg (1995).

## 5.3 Teorema 11: cota inferior para IS [DEM][LEAN][ENUM]

**Enunciado.** Si las $d$ revelaciones son compartidas en todo camino y el valor de referencia tiene masa $\pi$,
para **cualquier** propuesta por revelación (adaptativa, no necesariamente mezcla):
$\max_mE_Q[W_m^2]\ge(2/(1+\pi))^d$. Igualdad con la mezcla 1/2.

**Demostración (truco del adversario).** Ponga una ley $\mu$ sobre máscaras: cada bit es 0 con prob.
$\mu_0=\frac1{2(1+\pi)}$. Entonces $\sum_m\mu(m)W_m^2=\prod_t(\mu_0w_t(0)^2+\mu_1w_t(1)^2)$. Condicionando paso a paso,
cada factor tiene media $\mu_0V_0+\mu_1V_1$. Con Cauchy–Schwarz y la identidad
$(1+\pi)^2(1-p)+(1-\pi)^2p-4p(1-p)=(1+\pi-2p)^2\ge0$, esa media es $\ge\frac2{1+\pi}$ para cualquier $p$. Iterando,
la media ponderada de $E[W_m^2]$ es $\ge v^d$, y el máximo es mayor que la media. □

**Lectura:** dentro de IS, la dependencia $v^d$ **no se puede evitar**, y marginalizar la moneda es lo que la baja de
$2^d$ a $v^d$.

**Antecedentes:** Guo et al. (2017) muestran $\Omega(2^H)$ para una política de comportamiento fija y alguna de
evaluación; Jiang y Li (2016) dan una cota de Cramér–Rao en árboles. Lo nuestro: para **toda** propuesta, con la
constante exacta y alcanzada.

**Pregunta:** *"¿Es una cota inferior para cualquier método?"* — No, solo para el estimador IS sin normalizar con
propuesta por revelación. En el propio mundo de la cota, la media simple $\bar D$ tiene varianza $a(1-a)/n$: la cota
habla del estimador, no del problema. La cota intrínseca está abierta.

## 5.4 Teorema 12: truncamiento [DEM][LEAN parcial][ENUM]

**Enunciado.** Cortando el peso antes de la $(d+1)$-ésima revelación compartida:
$L^{(d)}\le a_m\le U^{(d)}$ con $U^{(d)}-L^{(d)}=P_m(M>d)$.

**Demostración.** $a_m=E_m[D;M\le d]+E_m[D;M>d]$. El primero es $L^{(d)}$ (Teorema 9). El segundo está entre 0 y
$P_m(M>d)$. Como se sabe que la siguiente revelación será compartida **antes** de ver su valor, el evento $M>d$ se
decide en un tiempo de parada y su probabilidad bajo $m$ es $E_Q[W^{(d)};M>d]$. □

**Por qué importa:** quita la hipótesis "$M\le d$ siempre": el certificado es válido sin suponer nada del
solapamiento; el precio es un sesgo $\le\max_mP_m(M>d)$.

## 5.5 Certificado sin unión sobre máscaras [DEM]

**Enunciado.** Con prob. $\ge1-\gamma$: $R_{\mathrm{het}}\le\max_m\hat U_m+\sqrt{2v^d\log(K/\gamma)/n}$.

**Demostración.** Sea $m^\star$ la máscara de máximo riesgo (fija aunque desconocida). Los sumandos
$D_iW_{i,m^\star}$ son $\ge0$ con segundo momento $\le v^d$. Maurer: $P(\bar X\le\mu-t)\le e^{-nt^2/(2v^d)}$ (prueba:
$e^{-\lambda x}\le1-\lambda x+\lambda^2x^2/2$ si $x\ge0$, y Chernoff). Así $a_{m^\star}\le\hat a_{m^\star}+r\le\max_m\hat a_m+r$. □

**Clave:** no hace falta unión sobre $2^q$ máscaras ni el rango $2^d$, porque solo se usa la cola **inferior** en
**una** máscara fija. **Pero** solo da **validez**: no garantiza que el certificado esté cerca de $R_{\mathrm{het}}$
(para eso hace falta el rango).

**Antecedentes:** la desigualdad es de Maurer (2003); Kuzborskij et al. (2021, Lema 2) la usan para el
denominador del estimador autonormalizado y hacen **unión** sobre candidatos. El argumento del maximizador fijo no
aparece allí.

---

# 6. Teorema 13: certificado local en una caja [DEM][LEAN parcial][ENUM]

**Pregunta práctica:** "mi conclusión escalar en $\rho=r$, ¿resiste heterogeneidad de $\pm\eta$?".

**Enunciado.** Con propuesta $\lambda=r$:

1. $E_Q[DW_{\boldsymbol\rho}]=H(\boldsymbol\rho)$ con $W_{\boldsymbol\rho}=\prod[\rho_tw_t(1)+(1-\rho_t)w_t(0)]$.
2. $E[w_t(\rho_t)^2\mid\cdot]=1+(\rho_t-r)^2\kappa$, $\kappa(\pi,r)=\frac{(1-\pi)^2}{r+(1-r)\pi}+\frac{1-\pi}{1-r}$.
3. Con prob. $1-\gamma$: $\sup_{\mathrm{caja}}H\le\max_{\mathrm{vértices}}\hat H+\sqrt{2(1+\kappa\eta^2)^d\log(1/\gamma)/n}$.

**Demostración de 2.** Objetivo $-$ propuesta $=(\rho-r)(\delta_x-P)$. Entonces
$E[w^2]=\sum_y\frac{T(y)^2}{Q(y)}=\sum_y\frac{(Q+(\rho-r)(\delta_x-P))^2}{Q}=1+0+(\rho-r)^2\sum_y\frac{(\delta_x-P)^2}{Q}$
(el término cruzado es $2(\rho-r)\sum(\delta_x-P)=0$). La suma: en $y=x$, $(1-\pi)^2/(r+(1-r)\pi)$; fuera,
$\sum P(y)^2/((1-r)P(y))=(1-\pi)/(1-r)$. □

**Números.** $r=1/2$, $R=10$: $\kappa=4\cdot9/11\approx3{,}27$. Con $d=11$ y $\eta=0{,}10$: factor
$(1{,}0327)^{11}\approx1{,}42$, frente a $v^{11}\approx720$ en todo el cubo. Radio "gratis":
$\eta\le1/\sqrt{\kappa d}\approx0{,}17$ (observado en el piloto ≈ 0,15). Con $r=0{,}9$: $\kappa\approx10$, radio
$\approx0{,}10$ y, en la práctica, 0,05.

**Coherencia:** con $r=\eta=1/2$ (todo el cubo), $1+\kappa/4=v_R$: se recupera el Teorema 10.

**Versión adaptativa (la que se usa en los datos).** Con daño raro, $E[DW^2]$ es mucho menor que $E[W^2]$. Se
estima una cota superior de $E[DW^2]$ en el vértice maximizador con Maurer aplicado a $Y=DW^2$ (su segundo momento
se acota con el cuarto momento local $m_4$), y se usa en el radio; dos sucesos de prob. $\gamma/2$ cada uno.
Cobertura: 0 fallos en 25.200 certificados en mundos exactos.

**Pregunta difícil:** *"Dice 'independiente de $d$', pero el radio encoge como $d^{-1/2}$: la exponencial sigue
ahí."* — Correcto y el artículo lo dice: el coste es independiente de $d$ **dentro** de la caja de radio
$(\kappa d)^{-1/2}$; para cajas mayores crece como $(1+\kappa\eta^2)^d$. No hay magia: es el precio de la
heterogeneidad lejos de la diagonal. Para $q=11$, el radio útil (0,10–0,15) es práctico.

---

# 7. Teorema 14: dureza computacional [DEM][ENUM]

**Enunciado.** Decidir $R_{\mathrm{het}}\ge\theta$ exactamente es NP-difícil incluso si cada camino tiene como mucho
$d=2$ revelaciones compartidas.

**Reducción desde MAX-CUT.** El prefijo elige un "artilugio":

* arista $(a,b)$ con prob. $\frac1{2|E|}$: $A$ paga $X_0\oplus X_1$, $B$ lee $X_0$ en la ranura $a$ y $X_1$ en la $b$
  y paga $Y_0\oplus Y_1$. Si se conservan las dos, $C_B=C_A$: daño 0. Si no, $C_B$ es independiente de $C_A$:
  $P(C_B=1,C_A=0)=1/4$. Así $a=(1-m_am_b)/4$.
* vértice $v$ con prob. $\frac{\deg v}{4|E|}$: $A$ paga $X_0$, $B$ lee $X_0$ en la ranura $v$ y paga $1-Y_0$.
  Conservando: daño $\iff X_0=0$: 1/2; refrescando: 1/4. $a=(1+m_v)/4$.

Suma: $a_m=\frac18-\frac{\sum_em_am_b}{8|E|}+\frac18+\frac{\sum_v\deg(v)m_v}{16|E|}=\frac14+\frac{\mathrm{cut}(m)}{16|E|}$,
usando $\mathrm{cut}=\sum_v\deg(v)m_v-2\sum_em_am_b$. Probabilidades: $\frac{|E|}{2|E|}+\frac{2|E|}{4|E|}=1$. □

**Alcance honesto.** $\mathrm{maxcut}\ge|E|/2$, así que $R_{\mathrm{het}}\in[9/32,5/16]$: aproximar con error constante es
trivial. La dureza es del cálculo **exacto**. Y nunca se pierde validez: basta una cota superior del máximo.

**Algoritmo positivo:** el estimador es una suma de productos por episodio; su máximo se calcula por eliminación
de variables en $O(F2^{w+1})$ ($w$ = anchura inducida). En los datos reales ($q=11$, $w=10$): milisegundos.

---

# 8. Verificación

* **Lean 4.19 + Mathlib:** 42 teoremas, `lake build` correcto (re-ejecutado el 18-12-2026), sin `sorry`, `admit`
  ni axiomas propios; solo `propext`, `Classical.choice`, `Quot.sound` (dos teoremas no usan ninguno).
* **Qué no está en Lean:** concentración; el paso "ley producto = refresco total" de la cota de cruce; el contenido
  probabilístico del truncamiento (`truncation_sandwich` es solo álgebra); $U$ aleatorio; máscaras
  espaciales/adaptativas; el conjunto "todas menos la última"; la igualdad de **leyes conjuntas** del Teorema 2 (Lean
  solo iguala las curvas de daño); el enlace entre los Teoremas 10–11 (probados para un proceso abstracto de núcleos)
  y el modelo de dos campos; dureza. **No diga "formalizado de extremo a extremo" sin estas salvedades.**
* **Enumeración exacta:** 6.000 cambios de medida, 22.800 truncamientos, 2.250 asimetrías, 400 B&B, 450 VE: 0
  discrepancias.
* **Cobertura:** 0 fallos en 8.400 certificados de cada tipo y en 25.200 adaptativos (21 mundos exactos).

---

# 9. Experimentos: cómo leerlos

## 9.1 Piloto (exploratorio, datos de desarrollo)

36 datasets de P1 del estudio original: robustez a ±0,10 en 25/30 (mezcla) y 27/30 (ICM) de los escalarmente
seguros; 0/192 cambios certificados; menor robustez donde la decisión cambia entre $\rho=0$ y $\rho=1$; la hipótesis
"$M$ explica el radio" no se sostuvo y se retiró. **Sirvió para fijar las hipótesis, no para confirmarlas.**

## 9.2 Confirmación preregistrada

* **Datos:** 90 + 90 datasets de OpenML elegidos por una regla congelada con semilla **diseñada** para excluir el
  corpus original. **La exclusión fue incompleta:** una auditoría posterior fila a fila (D-C6) encontró 17 que
  comparten registros con él (p. ej. `thyroid-allbp`, que la propia D-C2 nombraba como copia, se aceptó), y cinco
  nombres aparecen en ambos paneles (9 pares comparten filas). Sin esos 17: H3′ 58/66, H5a 50/55, H5b 50/61, con $p_{\mathrm{Holm}}\le2{,}1\times10^{-4}$.
* **Protocolo congelado con hashes antes de ver datos.** Cuatro desviaciones, todas antes de ver resultados y
  ninguna cambia pruebas ni umbrales (D-C1, D-C2: excluir copias; D-C3: aislar un fallo nativo de pandas; D-C4: fallo al
  guardar el JSON).
* **Resultados:** H3′ 66/74 (0,89), H5a 54/62 (0,87), H5b 56/67 (0,84) frente a $p_0=0{,}6$; $p$ de Holm
  $<10^{-4}$. H2: 0/720, **sin potencia** (la cota inferior $L$ vale 0 en los 543 casos seguros). Global y
  Lipschitz: 0 **por construcción**.

**Lo que significa:** en esta población, si la decisión escalar en $\rho=1/2$ es segura **con un margen de ≈0,03**
(UCB ≤ 0,07), se puede certificar que sigue siéndolo aunque cada una de las 11 revelaciones tenga su propia
probabilidad de compartir entre 0,4 y 0,6. La robustez certificada coincide en un 97–100 % con ese margen: el
certificado añade una garantía cuantitativa, no un poder discriminante nuevo.

**Lo que NO significa:** que la heterogeneidad nunca importe (el Teorema 2 dice que puede), ni nada sobre cajas
grandes, otros optimizadores u otros presupuestos.

## 9.3 Preguntas difíciles sobre los experimentos

1. *"$p_0=0{,}6$ es un umbral elegido para ganar."* — Se fijó **antes** de ver datos confirmatorios, con potencia
   calculada desde el piloto (0,83). Con 0,84–0,89 observado, también se rechazaría $p_0=0{,}7$ en H3′ (66/74);
   pero eso es un análisis no preespecificado y no se reivindica.
2. *"El denominador (seguros) es aleatorio."* — La prueba es condicional a él, como estaba preespecificado; es la
   práctica habitual en proporciones condicionales.
3. *"Los certificados no son simultáneos; con 180 datasets habrá falsos."* — Sí: hasta un 5 % por curva. Aun
   restando 4 de 66, la proporción seguiría en 0,84.
4. *"¿Contaminación con el corpus de desarrollo?"* — **Sí, parcial, y se reconoce.** Al menos 17/180 (D-C6, post hoc),
   14 de ellos comprobados comparando las filas. La regla de contenido exigía igual número de variables y la misma tarea,
   y una columna de más o un objetivo distinto bastaban para burlarla. El análisis primario
   no se toca (prohibido cambiar criterios tras ver resultados); se añade un análisis de sensibilidad post hoc con el
   que las conclusiones no cambian. Hay que decirlo así, sin minimizarlo.
5. *"Los comparadores (global, Lipschitz) son de paja."* — **Es cierto**: con $q=11$, UCB$+11\eta>\alpha$ para todo
   $\eta\ge0{,}01$, y el radio global supera 1. No pueden certificar nada por construcción; el artículo ahora lo dice y
   no los usa como evidencia. Un comparador no vacío (p. ej. derivadas parciales estimadas por IS) queda pendiente.
6. *"¿Por qué no hay ningún cambio? ¿El método tiene potencia para detectarlos?"* — **No la tenía.** $L(\eta)=0$ en
   los 543 casos seguros: el radio de Bernstein con unión sobre $2^{11}$ vértices y rango a priori es 0,13 en
   $r=0{,}5$, $\eta=0{,}10$, y mayor que 1 en $r=0{,}9$. H2 se informa solo porque estaba preregistrada; no dice nada
   sobre la frecuencia de cambios.
6b. *"Las caídas en $r=0{,}9$ y en $\eta=0{,}25$ confirman la teoría de $\kappa$."* — No: son el **suelo** del
   certificado (0,0998 y 0,151 con daño nulo), independiente de los datos. Reflejan el límite del método.
7. *"E1 es trivial."* — En parte sí: una curva que cruza $\alpha$ tiene poco margen. El artículo lo dice y lo deja
   como exploratorio.

---

# 10. Preguntas difíciles generales (y respuestas)

1. **"¿Dónde está la BO?"** — El objeto es la **evaluación** de optimizadores adaptativos (BO incluida), no un
   optimizador. Los experimentos usan GP-EI, mezcla de transferencia e ICM reales.
2. **"El principio del solapamiento efectivo del título no se demuestra."** — Se demuestra en su forma de
   **validez**: $N_{\mathrm{sim}}\propto v^d$ (sin $q$) con cota inferior IS igual; $T_{\mathrm{solve}}\propto2^w$. No se
   demuestra una cota inferior intrínseca ni la precisión sin rango.
3. **"¿Por qué $\lambda=1/2$ si en vuestras ablaciones $\lambda=1/4$ a veces es mejor?"** — $\lambda=1/2$ es óptimo
   en el **peor caso**; con daño conocido se puede adaptar, pero hay que hacerlo con división de muestra para no
   perder validez. Abierto.
4. **"¿Qué pasa con $q=26$ (presupuesto 30)?"** — El certificado local sigue siendo barato si el radio es
   $\lesssim(\kappa\cdot26)^{-1/2}\approx0{,}11$; el máximo exacto depende de la anchura $w$, que hay que medir.
5. **"¿Es correcto llamar 'realizable' a un ejemplo con dados de 6 caras?"** — Realizable significa: dos políticas
   deterministas que leen campos aleatorios independientes, sin relecturas, con coste función de lo leído. El
   ejemplo cumple todo eso; además hay versiones sin prefijo y con políticas BO.
6. **"¿Qué parte hizo una IA?"** — Decisión y declaración del autor (ver `submission_checklist.md`). Todas las
   afirmaciones están etiquetadas, verificadas por enumeración exacta, y las centrales en Lean; el autor debe
   poder rehacer cada demostración con este informe.

---

# 11. Limitaciones sin resolver (resumen)

Ver `paper/limitations.md`. Las cinco que más preguntarán:

1. Certificado global inaccesible con $d\approx q$; solo el local es útil.
2. Precisión (no solo validez) del certificado global.
3. Cota inferior intrínseca (no solo IS) en la clase realizable.
4. Conjunto identificado exacto (problema bilineal); supremo sobre máscaras dependientes de la historia.
5. Alcance empírico: un entorno HPO, tres políticas, cajas $\le0{,}25$; validez por curva.
