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

## D-C5. Auditoría de solapamiento posterior a los resultados (18-12-2026, **después** del análisis confirmatorio)

**No es un cambio del análisis primario**, que se mantiene tal como se calculó (`results/confirm/analysis_confirm.json`).
Una revisión adversarial interna (asistida por IA, `paper/reviewer_2_report.md`, M2) encontró que la exclusión
del corpus de desarrollo fue incompleta. `experiments/confirm/overlap_audit.py` (escrito después de los
resultados) identifica 13 datasets aceptados que probablemente comparten registros con el corpus de Coupled-Harm-BO:

* 11 por relaciones documentadas (mismos registros con otra columna u otro objetivo, subconjunto o re-subida):
  `Fetal_cardiotocography` (= `cardiotocography`, una columna más), `communities_and_crime`, `crimecommunitynums2`,
  `communities-and-crime-binary` (registros de `us_crime`), `electrical_grid_stability…classification`
  (= `grid_stability`), `cholesterol` y `heart-statlog` (registros de Cleveland), `thyroid-allbp` (**nombrado como
  copia en D-C2 y aun así aceptado**), `TabClustPFN-openml-16` (re-subida de `mfeat-karhunen`), `TabClustPFN-uci-breast`
  (`breast_cancer` sin faltantes), `glass` (contiene a `glass2`);
* 2 por una coincidencia automática débil de huella (filas ±2 % y proporciones ±0,02 sin exigir igual número de
  variables): `rl` y `Phishing_Legitimate_full` (probables falsos positivos; se incluyen para ser conservadores).

Causas: la regla de contenido de D-C2 exigía igual número de variables; la regla de nombres no eliminaba el prefijo
`TabClustPFN-openml-`. Además, cinco nombres aparecen en ambos paneles, y `S1`/`S3` parecen bancos sintéticos de
agrupamiento que el filtro de datos artificiales no detectó.

**Análisis de sensibilidad (post hoc):** sin los 13, H3′ 58/66 = 0,88, H5a 49/55 = 0,89, H5b 54/65 = 0,83; todas
con $p_{\rm Holm}<10^{-4}$. Las conclusiones no cambian, pero el conjunto confirmatorio **no** es enteramente nuevo
ni consta de 180 unidades independientes, y así se declara en el artículo.

## D-C6. Auditoría a nivel de registro (22-12-2026, post hoc): corrige D-C5 y la causa indicada en D-C3

**Sustituye al recuento de D-C5.** Aquella lista (11 relaciones documentadas + 2 coincidencias de huella dentro de la
misma tarea) era incompleta y contenía dos falsos positivos. `experiments/confirm/record_overlap_fetch.py` y
`record_overlap.py` comparan ahora las **filas reales** de los 180 datasets confirmatorios con las de los 319 del
corpus de desarrollo y entre sí (73.530 pares), sin usar nombre, tarea ni número de variables.

* **17 datasets proceden de la misma fuente que uno del corpus de desarrollo** (10 de clasificación, 7 de regresión):
  14 verificados fila a fila (coincidencia ≥ 0,85, azar ≤ 0,002) y 3 documentados que no se pueden detectar comparando
  filas (`TabClustPFN-openml-16`, `TabClustPFN-uci-breast`, `BNG(mv)`).
* **No estaban en D-C5:** `ada_prior` (⊂ `adult`), `autoHorse` (= `auto_insurance_losses`), `news_channel` y
  `news_popularity2` (⊂ `OnlineNewsPopularity`), `Fetal_cardiotocography` del panel de regresión, y `BNG(mv)`.
* **Falsos positivos de D-C5, retirados:** `rl` y `Phishing_Legitimate_full` no comparten filas con el corpus.
* **Dentro de la muestra** hay 10 pares con las mismas filas (9 entre paneles: `bank8FM`, `triazines`,
  `melbourne_airbnb`, `Fetal_cardiotocography`, `support`/`Support2`, `arsenic-*`, Cleveland y dos de Communities and
  Crime; 1 dentro de regresión, también de Communities and Crime), además de `servo`, igual por nombre.
* **Causa en `thyroid-allbp`:** D-C5 la atribuía al número de variables; también difieren la codificación del objetivo
  y el nombre de familia, así que ninguna de las reglas podía detectarlo.

**Sensibilidad sin los 17:** H3′ 58/66 = 0,88; H5a 50/55 = 0,91; H5b 50/61 = 0,82; $p_{\rm Holm}$ = $1{,}3\times10^{-6}$,
$1{,}0\times10^{-6}$ y $2{,}1\times10^{-4}$. Las tres siguen apoyadas. El análisis primario no cambia. Los umbrales de
la comparación se eligieron viendo las puntuaciones; todas las parejas con señal están en
`results/confirm/record_overlap.json`. No se detectan tablas recodificadas, reescaladas o solo con columnas de pocos
valores, de modo que 17 es una **cota inferior**.

**Causa real de D-C3.** El fallo nativo que rechazó `openml-46055` y `openml-43471` se produce en
`pandas.to_numeric` (llamado por `corpus.py`, línea 221), no en pyarrow como se escribió (`openml-43471` falla además al
leerlo por separado). La regla, el rechazo y los resultados no cambian. El comentario de `select_confirm.py` conserva la
atribución antigua porque el fichero está congelado.
