# Protocolo confirmatorio — CONGELADO

**Congelado el 17-12-2026** en el commit que introduce este texto y `FROZEN_CODE_CONFIRM.sha256`, **antes de
consultar OpenML** y de calcular cualquier resultado sobre los datos confirmatorios. Las hipótesis y el plan
de análisis son los de `HYPOTHESES.md` y `STATISTICAL_ANALYSIS_PLAN.md` (fijados tras el piloto de desarrollo,
`docs/PILOT_PHASE6.md`). Cualquier cambio posterior se registrará en `DEVIATIONS.md` con fecha y motivo, y los
resultados afectados dejarán de ser confirmatorios.

## A. Datos (opción A elegida por el investigador el 17-12-2026)

Datasets reales nuevos de OpenML, disjuntos del corpus de Coupled-Harm-BO. Script:
`experiments/confirm/select_confirm.py`.

1. **Candidatos:** todos los datasets *activos* de OpenML (`/data/list/status/active`, paginado; un error de red
   aborta, no trunca la lista).
2. **Elegibilidad:** las reglas de metadatos de Coupled-Harm-BO (`corpus.eligible_meta`, código congelado del
   original), para clasificación y para regresión.
3. **Exclusiones previas:** todo `did` presente en cualquier sección (`datasets`, `duplicates`, `excluded`) de los
   dos manifiestos del original; los nombres que coinciden con las listas `ARTIFICIAL` o `ANONYMISED` del
   original; una sola versión por nombre normalizado (la versión activa más alta).
4. **Orden:** permutación aleatoria con semilla 20261217 (clasificación) y 20261218 (regresión).
5. **Construcción y aceptación** en ese orden, con `corpus.build_one` del original: mismas descargas (Parquet de
   `data.openml.org` o ARFF verificado por md5), mismo preprocesado y submuestreo a 2.000 filas. Se acepta un
   dataset si se construye sin error, no está etiquetado como artificial ni anonimizado, y **no es duplicado**
   (`corpus.same_dataset`, la regla conservadora del original) de ningún dataset del corpus original ni de uno
   ya aceptado.
6. **Parada:** 90 datasets aceptados por tarea (la potencia exige ≥ 75). Si se agotan los candidatos antes, se
   analizan los aceptados y se reporta.
7. Se publica el registro completo de decisiones (`results/confirm/manifest_<tarea>.json`): identificador,
   versión, sumas de comprobación y motivo de cada aceptación o rechazo.

## B. Tablas, políticas y episodios

* Tablas: `tables.one` del original sin cambios (panel P1: SVC + *balanced accuracy* para clasificación; P3: SVR
  + R² recortado para regresión), 64 configuraciones × 10 particiones.
* Fuente de transferencia: regla *nearest* del original (`episodes.choose_source`) dentro del conjunto
  confirmatorio de la misma tarea.
* Políticas, coste, prefijo, δ = 0,005: los del original (fase 3), importados con verificación de hash.
* Episodios (`experiments/confirm/episodes_confirm.py`): 3.000 por dataset, brazo (mezcla e ICM 0,5) y centro
  (λ ∈ {0,5; 0,9}); 400 episodios de extremos (ρ = 0 y ρ = 1) para la exploratoria E1.
* Entorno: `.venv-upstream`, con las versiones fijadas del original (`requirements.txt` de coupled-harm-bo).

## C. Análisis

`experiments/confirm/analyse_confirm.py`, exactamente como en `STATISTICAL_ANALYSIS_PLAN.md`:
* H3′, H5a y H5b con binomial exacta unilateral frente a p₀ = 0,6 y Holm al 0,05;
* H2 descriptiva; E1 exploratoria.

Los resultados se publican tanto si las hipótesis se respaldan como si no.

## D. Exclusiones y fallos

Solo por fallo técnico (tabla no generable tras un reintento) o por objetivo constante, con motivo registrado.
Ningún dataset se excluye por sus resultados.
