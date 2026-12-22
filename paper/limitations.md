# Limitaciones (fase 8)

*Lista exhaustiva de lo que el artículo **no** demuestra o no puede afirmar. Cada punto indica dónde aparece en el
manuscrito. Las etiquetas siguen `docs/MATH_PHASE1_2.md`.*

## Teoría

1. **El certificado sobre todo el cubo no es práctico con solapamiento casi completo.** La validez exige
   $n\propto v^d$; en los datos reales $d\approx q=11$ y con 3.000 episodios el certificado global nunca baja de
   0,10 (0 certificaciones en el piloto y en la confirmación). El resultado útil es el local. (§5–6, Tabla 4.)
2. **"Independiente de $d$" solo en una caja que encoge.** El Teorema 13 da $n=O(\log(1/\gamma)/\varepsilon^2)$
   **si** $\eta\le(\kappa d)^{-1/2}$: el radio certificable baja como $d^{-1/2}$. Más allá, el coste crece como
   $(1+\kappa\eta^2)^d$. Que $\eta\asymp d^{-1/2}$ sea también **necesario** para estimadores de tipo IS es [CONJ].
3. **Validez frente a precisión.** El certificado (1) es válido sin término de rango, pero su exceso sobre
   $R_{\rm het}$ no está controlado sin él (cola superior pesada, rango $2^d$). (Supl. S5.)
4. **Cota inferior solo para IS.** El Teorema 11 acota cualquier propuesta por revelación; una cota inferior
   intrínseca (cualquier diseño, cualquier estimador) en la clase realizable está abierta.
5. **Dureza solo exacta.** NP-difícil con $d=2$ para el cálculo exacto o con precisión $O(1/|E|)$; en esas
   instancias $R_{\rm het}\in[9/32,5/16]$ y la aproximación aditiva constante es trivial. No hay separación
   estadística/computacional a precisión constante.
6. **Conjunto identificado exacto desconocido.** El LP no es agudo; en la clase del Teorema 2 el supremo está en
   $[1/8,11/72]$. Problema bilineal abierto.
7. **Máscaras dependientes de la historia.** El Teorema 9 repondera a cualquier máscara predecible, pero el
   **supremo** sobre ellas (problema de control) no se calcula.
8. **Hipótesis de modelado:** catálogo y valores finitos; políticas deterministas dada la información común; sin
   relecturas (o relecturas que devuelven la primera realización); conjunto compartido de parada. Una regla
   dependiente de valores invalida la identidad (contraejemplo 3/8 frente a 1/2).

## Formalización

9. Lean cubre las identidades y desigualdades centrales, **no**: desigualdades de concentración y validez de los
   certificados; el paso de modelado "ley producto = refresco total" de la cota de cruce; el encadenamiento
   detenido/no detenido del Teorema 12; información común aleatoria (Lean la fija); máscaras espaciales y
   adaptativas en el Teorema 9; las reducciones de dureza; la construcción de Makarov. (Supl. S7.)
10. La igualdad de la **ley conjunta** escalar del Teorema 2 es [ENUM] (polinomio de grado 2 en 5 puntos), no Lean.
10b. Los Teoremas 10 y 11 están en Lean para un proceso abstracto de núcleos por paso, no enlazado con el modelo de dos
    campos; `truncation_sandwich` es solo el paso algebraico; el conjunto "todas menos la última" que usan los
    experimentos no está en Lean.
10c. **El Teorema 2 solo vale para información de costes:** con $U$ registrado los mundos ya difieren, y con trazas el
    Teorema 9 identifica todos los $a_m$. No se exhibe un par de optimizadores bayesianos con ley conjunta idéntica.

## Empírico

11. **Validez por curva, no simultánea.** Cada certificado tiene error $\le\gamma=0{,}05$ para su dataset; no hay
    garantía conjunta sobre los 180 datasets. Las hipótesis se refieren a frecuencias de certificados.
12. **Alcance limitado:** dos paneles (SVC/exactitud equilibrada y SVR/$R^2$) de un único entorno HPO, presupuesto
    15, prefijo 3, tres políticas (GP-EI local, mezcla de transferencia, ICM 0,5), regla de fuente "nearest", cajas
    hasta $\eta=0{,}25$ y centros 0,5 y 0,9. Nada sobre otros optimizadores, presupuestos (p. ej. $q=26$), ni
    heterogeneidad grande.
13. **H2 no tenía potencia.** La cota inferior $L(\eta)$ vale 0 en los 543 casos escalarmente seguros: no se
    podía certificar un cambio salvo que la heterogeneidad subiera el daño ≈0,13 sobre la cota escalar en $r=0{,}5$,
    y en $r=0{,}9$ solo con $\eta=0{,}05$ y una subida ≈0,36. "0/720" **no** es evidencia de que los cambios sean raros. (Revisión
    interna, M3.)
13b. **"Robusto" ≈ margen escalar:** la robustez a ±0,10 coincide en un 97–100 % con $\mathrm{UCB}(h(\frac12))\le0{,}07$;
    el certificado añade una garantía cuantitativa (≈0,03 sobre la cota escalar), no poder discriminante nuevo.
13c. **Suelos del certificado:** con daño nulo el certificado vale 0,151 en $\eta=0{,}25$ ($r=0{,}5$) y 0,0998 en
    $\eta=0{,}10$ ($r=0{,}9$); los ceros en esas columnas son estructurales. Los comparadores global y lipschitziano no
    pueden certificar nada por construcción.
13d. **La teoría del solapamiento no se usa en los datos:** el análisis emplea $d=q=11$.
14. **E1 es en parte geométrico:** la falta de robustez donde la curva escalar cruza $\alpha$ entre los extremos
    refleja sobre todo el margen escalar, no heterogeneidad oculta.
15. **Contaminación confirmada (post hoc):** al menos 17 de los 180 datasets proceden de la misma fuente que uno
    del corpus de desarrollo (14 verificados fila a fila, 3 documentados; D-C6). `thyroid-allbp`, nombrado como copia en
    D-C2, se aceptó. Sin ellos, las tres hipótesis siguen apoyadas, pero solo en un análisis post hoc. Además, 9 pares
    comparten filas entre los dos paneles: no son 180 unidades independientes. El prerregistro se apoya solo en marcas de tiempo de git
    controladas por el autor; un registro externo con fecha lo reforzaría (requiere autorización).
16. **Descriptivos tardíos:** `descriptive_confirm.py` se escribió después del análisis confirmatorio (los
    elementos estaban preespecificados en el plan; su código no estaba congelado).
17. **N aleatorio:** el denominador de H3′/H5 (datasets escalarmente seguros) es aleatorio; la prueba binomial es
    condicional a él, como estaba preespecificado.
18. Los datos del piloto son de desarrollo (Coupled-Harm-BO, ya analizados); no se usan como evidencia
    confirmatoria.

## Bibliografía

19. Se leyó el texto completo de seis artículos de riesgo alto (Marichal et al. 2011; Rowland et al. 2020; Liu et
    al. 2020; Metelli et al. 2018; Kuzborskij et al. 2021; Kallus 2022); de Jiang y Li (2016) y Guo et al. (2017) solo
    se consultaron los pasajes pertinentes (Teorema 2; Teoremas 1–2 y Corolario 2). **No** se
    han leído los textos completos de Hesterberg (1995), Owen y Zhou (2000), Maurer (2003), Makarov (1981), Frank
    et al. (1987), Fan y Park (2010), Boros y Hammer (2002) ni Rosenberg (1972). Las entradas marcadas "classical"
    en `references.bib` no se han verificado en línea en esta sesión.
20. No se consultaron directamente Google Scholar, Semantic Scholar, OpenAlex, Crossref ni MathSciNet.
