# Errores, imprecisiones y matices encontrados en la propuesta (entregable 9)

Cada punto indica la sección del prompt maestro, el problema, la evidencia y la corrección adoptada.
"Correcto" significa que la afirmación se verificó y se mantiene.

| # | Sección | Afirmación | Veredicto | Evidencia / corrección |
|---|---|---|---|---|
| 1 | §3.2 | $q=11$ (B=15) y $q=26$ (B=30), prefijo 3, última lectura no influyente | Correcto | `study/common.py`, `study/episodes.py`, `phase5c/band30.py` (`Q = BUDGET - PREFIX - 1`) |
| 2 | §3.1–3.2 | Modelo cronológico como base | Matiz | El código original acopla **por configuración** (`u_x < rho`). La equivalencia con monedas cronológicas (demostrada en el JMLR) solo vale con $\rho$ común. Con $\rho$ heterogéneo los modelos difieren (ejemplo exacto: 11/32 frente a 5/16) |
| 3 | §4 | Teoremas 1 y 2 | Correcto, conocido | Rosenberg (1972); Boros–Hammer (2002). Formalizado en Lean |
| 4 | §4 tabla | Recuentos de máscaras y "más de 6.700 millones" | Correcto | $2^{26}\cdot100=6{.}710{.}886{.}400$ |
| 5 | §5.1 | Dimensión del núcleo $2^q-q-1$ | Correcto | Sobreyectividad de $a\mapsto b$ |
| 6 | §5.2 | Separación 256 y no realizabilidad | Correcto | Diagonal certificada $1/256$; no realizable por la cota de cruce ($p_0=0$) |
| 7 | §6 | Contraejemplo y tabla | Correcto, y más fuerte | Misma **ley conjunta** de costes para todo $\rho$ escalar, no solo misma curva |
| 8 | §6 | "Versión sin prefijo aleatorio" | Resuelto | Existe con $R=3$ (no con $R=2$ binario); variante que cruza 0,10 |
| 9 | §6 | "Versión con GP-EI y transferencia" | Resuelto parcialmente | Brecha positiva con las políticas archivadas (5 % de 120 micro-mundos, máx. 0,0154); sin cambio de decisión a 0,10 en esa familia; sin par de mundos GP con curva idéntica (no buscado aún) |
| 10 | §7 Prop. 4 | Cotas por estratos | Correcto, agudas | Lean + construcción extremal |
| 11 | §7.1 (ver también fase 2) | $R_{\rm het}\le\sqrt{2p_0}$ | Correcto bajo hipótesis que se cumplen en el modelo | Lean (núcleo finito). Matiz: dominada por Makarov cuando se conocen marginales; $\sqrt2$ óptimo; $p_0=h(0)$ es un punto de la curva escalar, lo que matiza la lectura de "independiente de la dimensión": requiere un único escalar del experimento homogéneo |
| 12 | §7.1 | "Integrando sobre $U$ y aplicando Jensen" | Correcto | Formalizado como Cauchy–Schwarz (`mixture_bound`) |
| 13 | §7.2 tabla | Valores numéricos | Correcto | Recalculados |
| 14 | §8.1 | "$S_A$ = configuraciones observadas por A" | Correcto (y es la elección segura) | Se puede quitar la última lectura de A si $C_A$ ignora su valor. **No** vale una regla "influyente" dependiente de valores: el conjunto compartido debe ser un conjunto de parada (contraejemplo exacto de la revisión adversarial: 3/8 frente a 1/2). Nuestra primera versión de este punto era errónea y se corrigió |
| 15 | §8.2 (formalizado en fase 3) | Teorema 5 | Correcto con condición | Condicionar en la **traza** de A; con $\sigma(X)$ completo la cancelación en posiciones no compartidas falla. Demostrado y formalizado (versión general con parada) |
| 16 | §8.3 | Pesos uniformes | Correcto | Test `test_uniform_weights_section_8_3` |
| 17 | §8.3 | Comparar índices de partición, no utilidades | Correcto y necesario | Con utilidades duplicadas, la coincidencia de valores sobreestima la coincidencia de índices; marginalizar índices es una variante a estudiar (no implementada) |
| 18 | §9 | Minimax "local" con $\lambda^*=1/2$, $V^*=2R/(R+1)$ | Correcto y más fuerte | Óptimo sobre **todas** las propuestas de una revelación y para cualquier marginal: $V^*=2/(1+P(x))$. Antecedente: mezclas defensivas (Hesterberg 1995) |
| 19 | §9.1 | $\mathbb E_Q[W_m^2]\le v_R^d$ si $M\le d$ | Correcto | Martingala predecible; Lean |
| 20 | §9.1 | Advertencia sobre $\mathbb E[v^M]$ | La sustitución es **falsa** | Contraejemplo exacto: $9/4>25/12$ (políticas que se sombrean) |
| 21 | §10 | Constantes de Bernstein | Correcto | Derivación explícita y test |
| 22 | §10.2 | Eliminar $2^d/\varepsilon$ | Resuelto solo para la **validez** de la cota superior | Maurer (2003) en la máscara maximizadora fija, sin unión sobre $2^q$ máscaras: $n=2v_R^d\log(1/\gamma)/\varepsilon^2$. La precisión del certificado sigue dependiendo de la cola superior (rango $2^d$) |
| 22b | §10 | Unión sobre $2^q$ máscaras ($q\log2$) | Innecesaria para la validez del certificado de $\max$ | Necesaria solo para intervalos simultáneos por máscara |
| 23 | §11 | Teorema 6 y "bajo la máscara objetivo" | Correcto | 22.800 comprobaciones exactas |
| 24 | §12 | Tabla del segundo ejemplo | Correcto | Reproducida exactamente |
| 25 | §13.2 | $O(\mathrm{poly}\,2^{w+1})$ | Plausible, no implementado | Advertencia: grafo primal probablemente denso con muchos episodios |
| 26 | §13.3 / §28 | Esperanza de eficiencia por $d$ | Falso como garantía computacional **exacta** | Cálculo exacto NP-difícil con $d=2$ (riesgo poblacional realizable; el caso del estimador es clásico). La aproximación a precisión constante queda abierta; en las instancias de la reducción es trivial |
| 30 | §12 (nuevo) | Certificación cerca de la diagonal | Añadido | Caja de semiancho $\eta$: factor $(1+\kappa\eta^2)^d$; coste sin exponencial si $\eta\lesssim1/\sqrt{\kappa d}$ (§7.7) |
| 27 | §28 | Compatibilidad estimador/factorización | Condicional | Compatible si el radio de confianza no depende de $m$ (varianza proxy uniforme $v_R^d$); con varianza empírica por máscara no |
| 28 | §16 | Citas `genui{...turn...}` | No resolubles | Sustituidas por referencias verificadas |
| 29 | §1 | "Prefijo compartido como información común $U$" | Correcto | Implementado así |
| 31 | §7.1 punto 5 | Cotas de Makarov como mejora | Correcto y más fuerte | Makarov es **agudo** en la clase realizable (construcción exacta) y domina a cruce, cruce inverso y cota espectral; en P1 es vacío (0/157 con DKW) |
| 32 | §14 | Vía de sensibilidad | Matiz | La cota $\beta$ es una cota de covarianza válida para todo acoplamiento: en el cubo heterogéneo no mejora a Makarov |
