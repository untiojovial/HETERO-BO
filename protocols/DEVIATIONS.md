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
