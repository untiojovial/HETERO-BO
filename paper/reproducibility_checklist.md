# Lista de reproducibilidad (fase 8)

*Comprobado el 22-12-2026 en el contenedor de trabajo (Linux, 4 núcleos, 15 GB RAM).*

| Elemento | Estado | Dónde / cómo |
|---|---|---|
| Código fuente completo | Sí | `src/heterobo/` (18 módulos, `mypy --strict` limpio) |
| Pruebas | Sí, 37 pasan | `python -m pytest -q` |
| Dependencias fijadas | Sí | `requirements-lock.txt` (Python 3.12); entorno del código original fijado aparte (`.venv-upstream`: numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0, pandas 2.3.3, pyarrow 21.0.0) |
| Integración continua | Sí | `.github/workflows/ci.yml` (pytest, mypy, validación exacta, Lean) |
| Formalización | Sí | `formal/` — Lean 4.19.0 + Mathlib v4.19.0; `lake build` OK el 22-12-2026; `Axioms.lean`: 42 teoremas, solo `propext`, `Classical.choice`, `Quot.sound` (2 sin axiomas); sin `sorry`/`admit`/`axiom` |
| Código original sin modificar | Sí | importado solo vía `reference/adapters/upstream.py` con verificación SHA-256 (`reference/upstream_manifest.json`, `coupled-harm-bo@10169685`) |
| Semillas | Sí | `seed_of(tag, panel, dataset, episodio)`; selección con semilla 20261217 |
| Resultados exactos | Sí | `results/exact/*.json` + `SHA256SUMS` |
| Resultados del piloto | Sí | `results/pilot*/` (datos de desarrollo) |
| Protocolo confirmatorio congelado | Sí | `protocols/` + `FROZEN_CODE_CONFIRM.sha256` (verificado con `sha256sum -c` antes del análisis) |
| Desviaciones | Sí, 6 | `protocols/DEVIATIONS.md` (D-C1…D-C4, previas a ver resultados; D-C5 y D-C6, auditorías post hoc) |
| Datos confirmatorios | Sí | `results/confirm/manifest_*.json` (decisiones y motivos), `tables/`, `records_*/`, `endpoints_*.json`; los ficheros de OpenML se descargan de nuevo con el mismo código y verificación de suma |
| Análisis | Sí | `analysis_confirm.json` (script congelado), `descriptive_confirm.json` |
| Tablas y figuras del artículo | Sí | `python scripts/make_paper_assets.py` → `paper/generated/`, `paper/figures/` (deterministas desde `results/`) |
| PDF | Sí | `paper/build.sh` (pdflatex + bibtex; TeX Live 2023) |
| Tiempo de cómputo | Documentado | Selección ≈ 40 min, tablas ≈ 50 min, episodios ≈ 2 h 40 min (4 núcleos), análisis < 5 min; exactos y Lean: minutos (Mathlib desde fuente: ≈ 1 h la primera vez) |
| Licencia | Sí | Apache-2.0 (`CITATION.cff`); el código original conserva la suya |
| DOI / archivo permanente | **No** | Requiere autorización expresa del investigador |

## Comandos

```bash
python -m pytest -q
cd formal && lake build && lake env lean HeteroBO/Axioms.lean; cd ..
python experiments/exact/validate_theory.py
python experiments/exact/counterexamples.py
python experiments/exact/coverage_study.py && python experiments/exact/coverage_adaptive.py
# confirmatorio (entorno fijado del original)
.venv-upstream/bin/python experiments/confirm/select_confirm.py --task classification --cache CACHE
.venv-upstream/bin/python experiments/confirm/build_tables_confirm.py --task classification --cache CACHE
.venv-upstream/bin/python experiments/confirm/episodes_confirm.py --task classification
# (ídem con --task regression)
python experiments/confirm/analyse_confirm.py
python experiments/confirm/descriptive_confirm.py
# auditoría de solapamiento fila a fila (D-C6; descarga ~500 tablas, ~6 min; comparación < 1 min)
.venv-upstream/bin/python experiments/confirm/record_overlap_fetch.py --cache CACHE --out COLS
python experiments/confirm/record_overlap.py --cols COLS --dev RUTA/coupled-harm-bo/coupling_paper/phase2/results
python experiments/confirm/overlap_audit.py
python scripts/make_paper_assets.py && paper/build.sh
```

## Riesgos de reproducción

* OpenML puede retirar o modificar datasets: la selección re-ejecutada hoy podría diferir. Los manifiestos y las
  tablas guardadas permiten reproducir **desde las tablas** sin descargar nada.
* Un fallo nativo de `pandas.to_numeric` con dos ficheros se aísla (D-C3, D-C6); en otra máquina podría no producirse, con lo
  que ese dataset podría aceptarse. La selección registrada es la de referencia.
