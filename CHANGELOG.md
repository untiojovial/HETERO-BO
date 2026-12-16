# Changelog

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
