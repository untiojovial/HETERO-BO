# Changelog

## 0.8.2 — 2026-12-25 (versión para doble ciego)

* `scripts/make_tmlr_anonymous.py`: PDF anónimo en plantilla TMLR (`paper/tmlr/`) y ZIP suplementario anónimo, con
  comprobación automática de rastros. Nada enviado.
* La forma de Bernstein de la diagonal se atribuye expresamente al artículo anterior (Lema 1).
* Versión JMLR: corregidos los encabezados de demostración; la revisión interna se describe como asistida por IA.

## 0.8.1 — 2026-12-22 (revisión de cierre de la fase 8)

* Auditoría de solapamiento **fila a fila** (`record_overlap*.py`, D-C6): 17/180 datasets (antes 13); sensibilidad
  recalculada. Corregida la causa del fallo nativo de D-C3 (`pandas.to_numeric`).
* Restaurada la numeración de teoremas del artículo, que una observación nueva había desplazado respecto a los demás
  documentos; retiradas afirmaciones ya refutadas que seguían en la carta, el README y los informes de fases 3, 7 y 8.

## 0.8.0 — 2026-12-18 (fase 8: publicación, NO enviado)

* `paper/`: manuscrito en formato JMLR (`main.tex`), suplemento, bibliografía, figuras y tablas generadas desde
  `results/` (`scripts/make_paper_assets.py`, `paper/build.sh`).
* Auditoría de prioridad con texto completo de 8 artículos; requisitos editoriales verificados (JMLR, TMLR).
* Revisión adversarial interna (revisión mayor) y respuesta: alcance del Teorema 2, prueba del Teorema 9 corregida
  (traza restringida), enunciado del Teorema 10 corregido, afirmaciones Lean acotadas, atribuciones (Guo Cor. 2,
  Metelli, Liu, Kallus, Kuzborskij).
* `experiments/confirm/overlap_audit.py` y desviación post hoc D-C5 (13/180 datasets solapados; sensibilidad).
* Matriz afirmación–evidencia, limitaciones, novedad, reproducibilidad, lista de envío, borrador de carta (no
  enviada) e informe de defensa en español.

## 0.7.0 — 2026-12-17 (fase 7: confirmación)

* Protocolo congelado; desviaciones D-C1…D-C4 (todas antes de ver resultados): exclusión de copias del corpus
  de desarrollo por nombre y por contenido, construcción aislada de cada dataset, serialización del análisis.
* Selección de 90 + 90 datasets OpenML nuevos; tablas, episodios y análisis confirmatorio en `results/confirm/`.
* H3′, H5a y H5b apoyadas (Holm); H2: 0/720 cambios certificados. `descriptive_confirm.py` (descriptivos
  preespecificados); `docs/CONFIRMATION_PHASE7.md`.

## 0.6.0 — 2026-12-17 (fase 6: piloto)

* Certificado local adaptativo en dos etapas (cuarto momento local; validez $1-\gamma$) y pesos para cualquier centro $\lambda$.
* Pilotos de desarrollo (36 datasets; centros 0,1/0,5/0,9; datasets con cambio en el JMLR); `phase6_analysis.py`;
  cobertura del certificado adaptativo; `docs/PILOT_PHASE6.md`; hipótesis, plan de análisis y protocolo confirmatorio
  completos (no congelados).

## 0.5.0 — 2026-12-16 (fase 5: implementación)

* `certificates.py` (registros, certificado global truncado, certificado local con intervalo de dos lados,
  despacho VE/B&B), `simulate.py` (ley exacta de caminos y muestreador en vivo), `cli.py` (`heterobo-certify`).
* Estudio de cobertura sobre 21 mundos exactos (`coverage_study.py`); `docs/IMPLEMENTATION_PHASE5.md`.

## 0.4.0 — 2026-12-16 (fase 4: complejidad)

* Teorema L1: cota inferior $v^d$ para cualquier propuesta IS por revelación (Lean: `LowerBound.lean`).
* `complexity.py`: eliminación de variables con anchura inducida; comprobación exacta de L1.
* Precisión de dos lados del certificado local en el piloto; estudio de escalabilidad; `docs/COMPLEXITY_PHASE4.md`.

## 0.3.0 — 2026-12-16 (fase 3: reutilización)

* Lean: `LazySampling.lean` (decisiones diferidas) y `OverlapTheorem.lean` (Teorema 5 de extremo a extremo en el
  modelo de campos, con frescura, fidelidad y pesos locales).
* `reuse.py`: reponderación a máscaras espaciales y adaptativas predecibles; propuesta sin eliminación (ablación).
* Ablaciones exactas (`reuse_ablation.py`), validación con políticas reales (`unbiasedness_real.py`),
  `docs/REUSE_PHASE3.md`.

## 0.2.0 — 2026-12-16 (fase 2: identificación)

* `realizability.py`: leyes condicionales, Makarov superior e inferior exactos, construcción de mundos que
  alcanzan Makarov, identidad de intercambio, cruce inverso, cota de asimetría, LP con curva escalar.
* Estudio de tightness (280 mundos), cotas marginales en P1 (exploratorio), `docs/IDENTIFICATION_PHASE2.md`.
* Lean: `Identification.lean` (intercambio, cruce inverso, núcleo de asimetría).

## 0.1.0 — 2026-12-16 (fases 0–2)

* Motor exacto de mundos adaptativos (máscaras cronológicas y espaciales), cambio de medida por solapamiento,
  truncamiento, cotas parciales, cota de cruce, Makarov, minimax, concentración, branch-and-bound certificado,
  reducciones MAX-CUT.
* Reproducción exacta de los dos ejemplos del prompt; contraejemplos nuevos.
* Formalización Lean 4.19 + Mathlib v4.19.0 de 26 resultados principales.
* Auditoría del trabajo original, revisión de prioridad, protocolos de desarrollo, decisión GO/NO-GO.
