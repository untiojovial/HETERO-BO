# Decisión GO / NO-GO tras las fases 0, 1 y 2 (entregable 10)

| Fase | Criterio (§24 del prompt) | Evidencia | Decisión |
|---|---|---|---|
| 0. Literatura | Contribución diferenciable de antecedentes directos | `literature/priority_audit.md`: teoremas 1–2 y minimax son conocidos/elementales; identidad de reutilización = IS secuencial. Diferenciable: no identificabilidad realizable con ley escalar conjunta idéntica, cota de cruce óptima, $v^d$ + refutación, certificado sin rango compatible con factorización, dureza con $d=2$ | **GO condicionado** (leer textos completos de referencias de riesgo alto) |
| 1. Teoría | Representación y contraejemplo correctos | Teoremas 1–3 demostrados, formalizados en Lean, reproducidos exactamente; versiones sin prefijo | **GO** |
| 2. Identificación | Cotas válidas y límites de realizabilidad delimitados | `docs/IDENTIFICATION_PHASE2.md`: Makarov agudo en la clase realizable y dominante sobre toda cota de una máscara; identidad de intercambio y asimetría aguda (multi-máscara); LP con curva escalar válido pero no agudo (§6: supremo en $[1/8,11/72]$, LP $1/6$); 0 violaciones en 280 mundos; cotas marginales vacías en P1 (0/157) | **GO**: certificar exige observar máscaras |
| 3. Reutilización (ver `docs/REUSE_PHASE3.md`: Teorema 5 formalizado para el conjunto compartido por defecto, reutilización para máscaras espaciales y adaptativas, ablaciones, validación con políticas reales) | Identidad exacta bajo adaptatividad | Teorema 5 demostrado (filtración de la traza, conjunto compartido de parada), Lean de la identidad genérica de IS con parada, 6.000 comprobaciones exactas | **GO** |
| 4. Complejidad (ver `docs/COMPLEXITY_PHASE4.md`) | Garantía no trivial basada en estructura | Validez con $n\propto v^d$ (truncamiento) y $\propto e^{c^2}$ en cajas $\eta=c/\sqrt{\kappa d}$; precisión con término de rango; **cota inferior: $v^d$ óptimo para IS** (Teorema L1, Lean); $T_{\rm solve}=O(F\,2^{w+1})$ por eliminación de variables; anchura real $q=11$: trivial; $q\gtrsim24$ sin estructura: inviable exacto | **GO**; cota inferior intrínseca abierta |
| 5. Implementación (ver `docs/IMPLEMENTATION_PHASE5.md`) | Coincidencia con enumeración exacta | Canal de certificación en biblioteca y CLI; cero discrepancias en todos los puntos del Estudio A; **cobertura**: 0 fallos en 8.400 certificados de cada tipo sobre 21 mundos exactos (incluidos GP); certificados conservadores (exceso mediano 0,074 con $n=3000$) | **GO** |
| 6. Piloto (ver `docs/PILOT_PHASE6.md`) | Evidencia de utilidad o fenómeno relevante | Certificado local adaptativo (válido, 0 fallos en 25.200; ×2 más ajustado en datos reales). P1 (36 datasets): robustez a ±0,10 certificada en 25/30 (mezcla) y 27/30 (ICM) de los escalarmente seguros; comparadores, 0. Cambios heterogéneos certificados: 0/192. Robustez menor donde la curva escalar es empinada (datasets con cambio en el JMLR). H4 sin apoyo | **GO por utilidad**; H3′ primaria, H2 descriptiva, H4 retirada |
| 7. Confirmación (ver `docs/CONFIRMATION_PHASE7.md`) | Resultados según protocolo | Opción A: 90 + 90 datasets OpenML (al menos 17 solapan con el corpus de desarrollo, D-C6; conclusiones intactas sin ellos); protocolo congelado, 4 desviaciones técnicas previas a ver resultados. H3′ 66/74 (0,89), H5a 54/62 (0,87), H5b 56/67 (0,84), todas $p_{\rm Holm}<10^{-4}$ frente a $p_0=0{,}6$. H2 (0/720): sin potencia, no informativa. Global y lipschitziano: 0 por construcción | **GO**: hipótesis confirmatorias apoyadas; el resultado es de robustez, no de cambios |
| 8. Publicación (ver `paper/`) | Contribución original y afirmaciones auditadas | Manuscrito JMLR (20 + 10 págs.), suplemento, matriz afirmación–evidencia, limitaciones, novedad con 6 textos completos leídos y 2 consultados, requisitos editoriales verificados (JMLR, TMLR), informe de defensa en español. **Revisión adversarial interna: revisión mayor**, aceptada punto por punto: Thm 2 restringido a información de costes (con trazas sí se identifica); 17/180 datasets confirmatorios solapan con el corpus de desarrollo (D-C6, post hoc; conclusiones intactas); H2 sin potencia; robustez ≈ margen escalar; afirmaciones Lean acotadas; reutilización = técnica conocida (Guo Cor. 2, Metelli, Liu) | **GO condicionado para un artículo teórico-metodológico de alcance acotado; NO enviado.** Antes de enviar: revisión humana experta, lecturas pendientes, decidir la relación con el artículo en revisión en JMLR, y preferiblemente un comparador no vacío y un diseño con potencia para cambios |

**Actualización tras la revisión adversarial (POPPER):** un fallo real corregido (conjunto compartido no de
parada); certificado sin unión sobre máscaras; dureza restringida al cálculo exacto. Ver `audits/COMMITTEE.md`.

## Recomendación

1. **Tipo de artículo**: teórico-metodológico sobre *límites de lo que se puede certificar* (imposibilidad,
   posibilidad estadística dependiente de $d$, dureza computacional con $d$ acotado). **No** forzar la etiqueta
   BO ni el optimizador (§15) mientras no se demuestre ventaja medible.
2. **Piloto hecho** (`docs/PILOT_OVERLAP.md`): $d\approx q$ en la mezcla, el certificado global no es práctico
   y el local sí. Reformular H3/H4 como "radio de robustez certificable $\eta\asymp1/\sqrt{\kappa d}$" antes de
   congelar el protocolo confirmatorio. Pendiente: varios centros $r$, precisión del certificado (división de
   muestra), más datasets.
3. **Teoría pendiente prioritaria:** cota inferior estadística en $d$; algoritmo por anchura de árbol.
4. **Revista** (aspiracional, sin verificar requisitos actuales): si se obtiene la cota inferior, COLT/JMLR
   o Mathematics of Operations Research; si no, JMLR/AISTATS como artículo metodológico.

**Actualización tras las fases 7 y 8** (sustituye a la redacción anterior, que extraía de H2 más de lo que permite).
En el estudio preregistrado, el 84–89 % de las decisiones escalarmente seguras se certifican robustas a $\pm0{,}10$,
esencialmente las que tienen un margen escalar de ≈0,03. H2 no tenía potencia: no se sabe si la heterogeneidad cambia
decisiones en la práctica. Los resúmenes de **costes** escalares no identifican la seguridad heterogénea; las mismas
simulaciones con trazas, sí. Cualquier envío requiere la autorización expresa del investigador.

No se ha enviado nada, ni publicado preprint, ni generado DOI.
