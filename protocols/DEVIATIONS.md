# Desviaciones

*Ningún protocolo confirmatorio congelado todavía; sin desviaciones.*

## D-C1. Regla de selección confirmatoria endurecida (17-12-2026, antes de calcular cualquier resultado)

**Qué ocurrió.** En la primera ejecución de `select_confirm.py` (congelado en `87820aa`), la regla aceptó copias
derivadas de datasets de OpenML que ya estaban en el corpus de Coupled-Harm-BO: re-subidas de 2.000 filas
(`*_seed_N_nrows_2000_…`, p. ej. `electricity`, `Higgs`, `kr-vs-kp`), envoltorios (`dataset_credit-g`,
`TabClustPFN-uci-…`) y `anneal`. 16 de los 38 aceptados antes de detenerla coincidían por nombre base con el
corpus original; además, se aceptaron series artificiales de NAB (`art_*`) y variantes casi idénticas de una
misma fuente (FOREX, timing-attack). La regla de duplicados del original no las detecta porque cambian el
número de filas o el nombre. Eso viola el requisito de disjunción del protocolo.

**Qué cambia (solo la selección, antes de cualquier tabla, episodio o análisis).**
1. Se excluye toda la familia `_seed_N_nrows_M` (re-subidas de otros datasets por construcción).
2. Nombre base sin envoltorios (`dataset_`, `TabClustPFN-uci-`, sufijo `-vN-hash`); se excluye si coincide con
   cualquier nombre de cualquier sección de los manifiestos originales.
3. Las listas `ARTIFICIAL`/`ANONYMISED` se aplican también al nombre base; se añade `^art_` (series
   artificiales de NAB).
4. Como mucho un dataset aceptado por familia de nombre base (`corpus.family`), de forma conservadora.

**Estatus.** No se había calculado ninguna tabla, episodio ni resultado. El registro de la ejecución detenida se
conserva en `results/confirm/D-C1_first_attempt_classification.log`. El código corregido se vuelve a congelar
(`FROZEN_CODE_CONFIRM.sha256`) en el commit que introduce esta entrada. Hipótesis, análisis, semillas y tamaños
no cambian.

## D-C2. Criterio de contenido frente al corpus original y host `openml.org` (17-12-2026, antes de calcular cualquier resultado)

**Qué ocurrió.** Con la regla D-C1, la segunda ejecución (detenida tras 57 aceptaciones) aún aceptó re-subidas
renombradas de datasets del corpus original (p. ej. `German-Credit-Data-Creditability-2` ≈ credit-g,
`TabClustPFN-pima-…` ≈ diabetes, `TabClustPFN-uci-landsat` = satimage, `thyroid-allbp`). Además, una descarga
falló porque redirige a `openml.org`, que no estaba permitido. Eso habría hecho depender la muestra de la red.

**Qué cambia.** (i) Tras construir cada candidato, se le excluye si tiene el mismo número de variables
originales que algún dataset del corpus original y las mismas proporciones de clase redondeadas (clasificación)
o cuantiles del objetivo a ±2 % (regresión), con independencia del número de filas. Es conservador: puede
excluir datasets distintos, nunca acepta una copia detectable. (ii) Se permite `openml.org` en el entorno
para que ninguna descarga falle por la red.

**Estatus.** Sin tablas, episodios ni resultados calculados. El registro de la ejecución detenida se conserva
en `results/confirm/D-C2_second_attempt_classification.log`. El código se vuelve a congelar en el commit que
introduce esta entrada. Nada más cambia.

## D-C3. Aislamiento técnico de la construcción de cada dataset (17-12-2026, antes de calcular cualquier resultado)

La tercera ejecución se abortó por un fallo nativo (*segmentation fault*) de pyarrow al leer un fichero Parquet
concreto (`openml-43471`). Ahora cada construcción se ejecuta en un proceso aislado; un fallo nativo o un
tiempo de más de 30 min se registra como error de construcción, que ya era motivo de rechazo en la regla. **La
regla de selección no cambia.** Se vuelve a ejecutar desde el principio con las mismas semillas (las descargas
están en caché y se verifican igual). Registros de la ejecución abortada:
`results/confirm/D-C3_third_attempt_*.log`. Un primer aislamiento con `Pool` se quedaba bloqueado cuando el proceso hijo moría (el resultado nunca llegaba); se sustituyó por un `Process` con tubería y código de salida antes de completar ninguna selección (`D-C3_fourth_attempt_classification.log`).

## D-C4. Serialización de la salida del análisis (17-12-2026, sin haber visto resultados)

La primera ejecución de `analyse_confirm.py` terminó con `TypeError: Object of type bool is not JSON
serializable` al **escribir** el JSON: `supported` era un `numpy.bool_`. El fallo se produjo antes de
imprimir o guardar ningún resultado. Corrección: convertir a `bool`/`float` de Python `supported`, `p_holm` y
`p`. Ningún cálculo, umbral, prueba ni dato cambia. Se vuelve a congelar el código y se ejecuta de nuevo.
