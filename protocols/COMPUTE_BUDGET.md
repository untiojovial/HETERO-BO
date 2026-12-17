# Presupuesto de cómputo

| Fase | Recurso usado | Notas |
|---|---|---|
| 0–2 (esta entrega) | ≈1 h de CPU (4 núcleos) en total para validación exacta, micro-mundos GP y Lean (compilación de Mathlib ≈1,5 h de reloj una sola vez) | Sin gasto externo |
| Piloto (propuesto) | ≈ 58 s de CPU por dataset y régimen y 200 episodios en el original; con trazas y $\lambda=1/2$, del mismo orden por episodio de B. Piloto de 20 datasets × 2 brazos × 2.000 episodios ≈ 4–6 h de CPU | Requiere aprobación si se amplía |
| Estudio C completo | Por estimar tras el piloto | — |
| Fase 6 (hecha) | ≈ 4 h de CPU (≈ 1 h de reloj en 4 núcleos): (36 + 12×2 + 12×3) datasets × 2 brazos × 3.000 episodios a ≈25 ms; cobertura adaptativa ≈ 25 min | BLAS de un hilo |
| Confirmatorio (estimado) | 75 datasets × 2 brazos × 2 centros × 3.000 episodios ≈ 6 h de CPU de episodios (≈ 1,6 h de reloj con 4 núcleos), más la generación de tablas del conjunto nuevo (horas, según el conjunto) | — |
