# Protocolo confirmatorio — BORRADOR, NO CONGELADO

Este fichero se congelará (con `FROZEN_CODE.sha256` actualizado y fecha) **antes** de acceder al conjunto
confirmatorio. Hasta entonces no tiene validez confirmatoria.

Esqueleto previsto:
1. Conjunto confirmatorio nuevo, disjunto del corpus de Coupled-Harm-BO (`DATA_SPLITS.json`).
2. Estimandos: $R_{\rm hom}$ (subdivisión certificada), $R_{\rm het}$ (certificado de Maurer truncado +
   branch-and-bound interrumpible), frecuencia de cambios de decisión.
3. Comparadores fijados en desarrollo (§20 del prompt).
4. Márgenes, $\alpha$, $\gamma$, $\delta$ y presupuestos fijados tras el piloto.
5. Análisis y corrección por multiplicidad fijados en `STATISTICAL_ANALYSIS_PLAN.md`.
