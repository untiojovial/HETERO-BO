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

## Empírico

11. **Validez por curva, no simultánea.** Cada certificado tiene error $\le\gamma=0{,}05$ para su dataset; no hay
    garantía conjunta sobre los 180 datasets. Las hipótesis se refieren a frecuencias de certificados.
12. **Alcance limitado:** dos paneles (SVC/exactitud equilibrada y SVR/$R^2$) de un único entorno HPO, presupuesto
    15, prefijo 3, tres políticas (GP-EI local, mezcla de transferencia, ICM 0,5), regla de fuente "nearest", cajas
    hasta $\eta=0{,}25$ y centros 0,5 y 0,9. Nada sobre otros optimizadores, presupuestos (p. ej. $q=26$), ni
    heterogeneidad grande.
13. **El fenómeno no aparece:** 0/720 cambios certificados. El estudio apoya la **robustez** de decisiones
    escalarmente seguras; no muestra que la heterogeneidad importe en la práctica. El Teorema 2 es una posibilidad
    teórica cuya frecuencia empírica, en esta población, es < 0,51 % (IC 95 %) **para cambios certificables** con
    3.000 episodios (no excluye cambios pequeños no certificables).
14. **E1 es en parte geométrico:** la falta de robustez donde la curva escalar cruza $\alpha$ entre los extremos
    refleja sobre todo el margen escalar, no heterogeneidad oculta.
15. **Contaminación residual posible:** la exclusión de copias del corpus de desarrollo es por nombre, familia y
    contenido (variables y proporciones/cuantiles dentro del 2 %). Una copia transformada (p. ej. variables
    renombradas y remuestreadas) podría pasar. Las desviaciones D-C1 y D-C2 se introdujeron tras ver que las
    primeras ejecuciones de **selección** aceptaban copias, pero antes de construir tablas o ver resultados.
16. **Descriptivos tardíos:** `descriptive_confirm.py` se escribió después del análisis confirmatorio (los
    elementos estaban preespecificados en el plan; su código no estaba congelado).
17. **N aleatorio:** el denominador de H3′/H5 (datasets escalarmente seguros) es aleatorio; la prueba binomial es
    condicional a él, como estaba preespecificado.
18. Los datos del piloto son de desarrollo (Coupled-Harm-BO, ya analizados); no se usan como evidencia
    confirmatoria.

## Bibliografía

19. Se leyó el texto completo de ocho artículos de riesgo alto (Marichal et al. 2011; Rowland et al. 2020; Liu et
    al. 2020; Metelli et al. 2018; Kuzborskij et al. 2021; Kallus 2022; Jiang y Li 2016; Guo et al. 2017). **No** se
    han leído los textos completos de Hesterberg (1995), Owen y Zhou (2000), Maurer (2003), Makarov (1981), Frank
    et al. (1987), Fan y Park (2010), Boros y Hammer (2002) ni Rosenberg (1972). Las entradas marcadas "classical"
    en `references.bib` no se han verificado en línea en esta sesión.
20. No se consultaron directamente Google Scholar, Semantic Scholar, OpenAlex, Crossref ni MathSciNet.
