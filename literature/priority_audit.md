# Auditoría de prioridad (Fase 0)

## Método y limitaciones

* Búsquedas realizadas el 16-12-2026 con la herramienta de búsqueda web del entorno (resultados con títulos,
  URL y resúmenes). Las bases Google Scholar, OpenAlex, Semantic Scholar, Crossref, IEEE Xplore, Springer y
  ScienceDirect **no se consultaron directamente**; sus registros solo aparecieron cuando la búsqueda web los
  devolvió. arXiv, PMLR, INFORMS, Project Euclid, Cambridge y JIPAM aparecieron como páginas de registro.
* **No se ha leído el texto completo** de ninguna referencia externa. Las afirmaciones sobre su contenido
  proceden de resúmenes y páginas de registro. Antes de enviar un artículo es obligatorio leer los textos
  completos de las referencias de riesgo alto o total y anotar teorema y página.
* No se fija un número de referencias; se priorizó la cercanía matemática.

## Búsquedas obligatorias (§16.1) cubiertas en esta fase

| Búsqueda | Resultado |
|---|---|
| multiaffine / diagonal restriction | Rosenberg 1972; Boros–Hammer 2002 |
| system reliability signature, heterogeneous components | Coolen–Coolen-Maturi 2012; Marichal–Mathonet–Waldhauser 2011 |
| partial identification / sharp bounds of harm / Makarov | Fan–Park 2010; Kallus 2022 |
| common random numbers BO | Pearce–Poloczek–Branke 2022 |
| conditional IS off-policy | Rowland et al. 2020; Liu–Bacon–Brunskill 2020; Wang–Agarwal–Dudík 2017 |
| minimax proposal / defensive mixtures | Hesterberg 1995; Owen–Zhou 2000 |
| desigualdad de cruce (precedencia estocástica, acoplamientos) | **No encontrada** |
| robust MDP rectangularity; bicausal OT | Goyal–Grand-Clément 2023; Moulos 2020 |
| noise sensitivity / revealment | Schramm–Steif 2010; O'Donnell–Saks–Schramm–Servedio 2005 |
| safe BO / DRBO | Sui et al. 2015; Kirschner et al. 2020 |
| confidence sequences | Howard et al. 2021 |
| Pendientes | nonuniform/anisotropic noise stability; marginalized IS; Rényi information radius; adaptive overlap LR; selective observation testing; thresholding combinatorial pure exploration; factor graph MAP treewidth (referencia de manual) |

## Veredicto por afirmación

Ver `novelty_matrix.csv`. Resumen:

* **Retirar como contribución** (mantener como lemas atribuidos): Teoremas 1–2; minimax $\lambda=1/2$.
* **Reformular**: no identificabilidad (citar fiabilidad de sistemas); identidad de reutilización (instancia de
  IS secuencial; reivindicar solo la reducción estructural).
* **Mantener**: no identificabilidad realizable con ley escalar conjunta idéntica; cota de cruce con
  $\sqrt2$ óptimo (riesgo medio, posible folclore); $v^d$ con refutación de la sustitución ingenua; certificado
  sin término de rango compatible con factorización; truncamiento predecible; NP-dificultad con $d=2$;
  no equivalencia cronológico/espacial.

## Criterio GO de la Fase 0

Existe una contribución diferenciable de los antecedentes directos **como teoría de identificación y
complejidad**; no como nuevo optimizador ni como nuevo estimador de IS. → **GO condicionado** a la lectura de
textos completos de las referencias de riesgo alto antes de redactar el artículo.
