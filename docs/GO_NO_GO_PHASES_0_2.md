# Decisión GO / NO-GO tras las fases 0, 1 y 2 (entregable 10)

| Fase | Criterio (§24 del prompt) | Evidencia | Decisión |
|---|---|---|---|
| 0. Literatura | Contribución diferenciable de antecedentes directos | `literature/priority_audit.md`: teoremas 1–2 y minimax son conocidos/elementales; identidad de reutilización = IS secuencial. Diferenciable: no identificabilidad realizable con ley escalar conjunta idéntica, cota de cruce óptima, $v^d$ + refutación, certificado sin rango compatible con factorización, dureza con $d=2$ | **GO condicionado** (leer textos completos de referencias de riesgo alto) |
| 1. Teoría | Representación y contraejemplo correctos | Teoremas 1–3 demostrados, formalizados en Lean, reproducidos exactamente; versiones sin prefijo | **GO** |
| 2. Identificación | Cotas válidas y límites de realizabilidad delimitados | Prop. 4 aguda; cruce válido y óptimo; ejemplo algebraico no realizable; brecha pequeña con GP real | **GO** |
| 3. Reutilización | Identidad exacta bajo adaptatividad | Teorema 5 demostrado (filtración de la traza), Lean general con parada, 6.000 comprobaciones exactas | **GO** |
| 4. Complejidad | Garantía no trivial basada en estructura | $n=O(v_R^d(q+\log1/\gamma)/\varepsilon^2)$ con truncamiento, sin hipótesis de solapamiento; dureza computacional con $d=2$ | **GO teórico**; **riesgo empírico alto**: en el brazo de transferencia de Coupled-Harm-BO $d\approx q$ |
| 5. Implementación | Coincidencia con enumeración exacta | 0 discrepancias en ≈37.000 comprobaciones (300 mundos) + tests | **GO** |
| 6. Piloto | Utilidad o fenómeno relevante | No iniciado (requiere regenerar trazas) | Pendiente |
| 7–8 | Confirmación / publicación | No iniciadas | Pendiente |

## Recomendación

1. **Tipo de artículo**: teórico-metodológico sobre *límites de lo que se puede certificar* (imposibilidad,
   posibilidad estadística dependiente de $d$, dureza computacional con $d$ acotado). **No** forzar la etiqueta
   BO ni el optimizador (§15) mientras no se demuestre ventaja medible.
2. **Siguiente paso inmediato (barato, desarrollo):** regenerar con el código congelado de Coupled-Harm-BO
   las trazas de un subconjunto de datasets de P1 y medir la distribución de $M$ (solapamiento efectivo
   influyente) por brazo, $\max_m a_m$ estimado con el certificado de Maurer truncado y el tamaño del
   árbol de ramificación. Si para los brazos que producen cambios de decisión $d\approx q$, H3/H4 deben
   reformularse (la contribución quedaría en imposibilidad + dureza + certificación para diseños con
   solapamiento moderado, como ICM).
3. **Teoría pendiente prioritaria:** cota inferior estadística en $d$; algoritmo por anchura de árbol.
4. **Revista** (aspiracional, sin verificar requisitos actuales): si se obtiene la cota inferior, COLT/JMLR
   o Mathematics of Operations Research; si no, JMLR/AISTATS como artículo metodológico.

No se ha enviado nada, ni publicado preprint, ni generado DOI.
