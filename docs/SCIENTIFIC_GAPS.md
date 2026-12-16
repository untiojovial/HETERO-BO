# Huecos científicos: qué está resuelto, qué es nuevo y qué falta

## 1. Ya resuelto en la literatura o en el trabajo previo (no reivindicar)

* Representación multiafín y extremos en vértices (Rosenberg 1972; Boros–Hammer 2002).
* Curva homogénea como polinomio de Bernstein con estratos cronológicos (Coupled-Harm-BO, JMLR).
* Cotas agudas de Makarov para la ley de una diferencia con marginales fijas (Makarov 1981; Frank, Nelsen y
  Schweizer 1987; Fan y Park 2010; Kallus 2022 para la fracción perjudicada).
* Mezclas defensivas en muestreo de importancia (Hesterberg 1995; Owen y Zhou 2000).
* Muestreo de importancia secuencial y condicional (Rowland et al. 2020; Liu, Bacon y Brunskill 2020).
* Desigualdad de Maurer (2003) para variables no negativas.
* NP-dificultad de la optimización pseudo-booleana general (Boros–Hammer 2002).
* Firmas de supervivencia con componentes de varios tipos (Coolen y Coolen-Maturi 2012): analogía entre
  estratos por peso y firmas; la firma con componentes heterogéneos no iid **no** se reduce a la firma
  (Marichal, Mathonet y Waldhauser 2011: la representación por firma vale para todo sistema coherente si y solo
  si los estados son intercambiables). Esto anticipa *en espíritu* la pérdida de información diagonal: con
  probabilidades de componente distintas, la fiabilidad no es función de la firma. **Riesgo de anticipación
  alto para la parte algebraica de la no identificabilidad**; lo nuevo es la versión realizable con políticas
  adaptativas y la igualdad de la ley conjunta escalar.

## 2. Nuevo en esta fase (pendiente de revisión externa)

| Resultado | Estado | Riesgo de anticipación |
|---|---|---|
| No identificabilidad realizable (ley escalar conjunta idéntica, sin prefijo, cruzando 0,10) | DEM, LEAN, ENUM | Medio |
| Cota de cruce $\sqrt{2p_0}$, hipótesis verificadas en el modelo, $\sqrt2$ óptimo | DEM, LEAN | Medio |
| Identidad de reutilización por solapamiento con pesos marginalizados | DEM, LEAN, ENUM | Alto (identidad) / medio (estructura) |
| Minimax global $\lambda^*=1/2$ para cualquier marginal | DEM, LEAN | Alto (elemental) |
| $\mathbb E[W^2]\le v^d$ y falsedad de la sustitución ingenua | DEM, LEAN, ENUM | Medio |
| Certificado superior por Maurer sin término de rango, compatible con factorización | DEM | Medio |
| Truncamiento con parada predecible | DEM, ENUM | Medio |
| NP-dificultad con $d=2$ (estimador y riesgo poblacional realizable) | DEM, ENUM | Bajo–medio |
| No equivalencia cronológico/espacial | ENUM | Bajo |

## 3. Huecos abiertos (por prioridad)

1. **Cota inferior estadística**: ¿es necesaria la dependencia exponencial en $d$? (IS con propuestas producto;
   estimadores arbitrarios por Le Cam/Fano.)
2. **Utilidad empírica del solapamiento**: en Coupled-Harm-BO el brazo que produce los cambios de decisión
   (mezcla) comparte ≈98,5 % de consultas: $d\approx q$ y la ganancia estadística desaparece
   (`docs/ORIGINAL_RESEARCH_AUDIT.md` §4). Hay que medir $M$ con trazas regeneradas antes de comprometer H3/H4.
3. **Algoritmo por anchura de árbol** y medición de $w$ en trazas reales.
4. **Cotas de realizabilidad** que usen toda la curva escalar, más finas que $\sqrt{2h(0)}$.
5. **Modelo espacial y máscaras dependientes de la historia** (control robusto, rectangularidad).
6. **Frecuencia de la brecha en HPO real** (Estudio D) y en un conjunto confirmatorio nuevo.
7. **Optimizador** (§15 del prompt): aplazado; solo si 1–6 lo justifican.
