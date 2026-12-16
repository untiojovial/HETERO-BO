# Protocolo de desarrollo (fases 0–6)

*Estado: activo desde 16-12-2026. No es confirmatorio.*

1. **Datos de desarrollo.** Mundos exactos sintéticos (Estudio A), micro-mundos GP (`experiments/exact/`) y el
   corpus de Coupled-Harm-BO (tablas $U[x,r]$ de P1/P2/P3 en la revisión `1016968`), que ya fue analizado y por
   tanto **nunca** se usará como evidencia confirmatoria.
2. **Regla de exactitud.** Toda identidad se valida primero por enumeración exacta en aritmética racional;
   se exige cero discrepancias (`experiments/exact/validate_theory.py`).
3. **Pilotos permitidos.** Medición de $M$, del segundo momento empírico, de la anchura de los certificados y
   del coste de ramificación en un subconjunto de datasets de P1 regenerando trazas con el código congelado
   original (sin modificarlo).
4. **Prohibido en desarrollo.** Mirar cualquier conjunto marcado como confirmatorio en `DATA_SPLITS.json`.
5. **Registro.** Cada análisis exploratorio se etiqueta como tal en `results/` y en el informe.
