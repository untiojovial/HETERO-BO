# Protocolo confirmatorio — BORRADOR COMPLETO, NO CONGELADO

Estado: hipótesis, estimandos, comparadores, márgenes y análisis especificados tras el piloto
(`HYPOTHESES.md`, `STATISTICAL_ANALYSIS_PLAN.md`). **Falta una sola decisión** antes de congelar: el conjunto
confirmatorio (`DATA_SPLITS.json`), que debe ser disjunto del corpus de Coupled-Harm-BO.

Al congelar:
1. Fijar la lista de datasets o la regla de selección, con huellas de contenido.
2. Actualizar `FROZEN_CODE.sha256` (código de la biblioteca y scripts confirmatorios) y hacer commit con fecha.
3. Generar las tablas HPO del conjunto nuevo con el código congelado de Coupled-Harm-BO (importado sin
   modificar) o con el equivalente acordado.
4. Ejecutar episodios y análisis exactamente como en el plan; publicar los resultados se respalden o no.

Comparadores (§20) incluidos en el informe: certificación escalar (Clopper–Pearson en el centro; banda de
Bernstein del original cuando proceda), protección lipschitziana, cotas marginales (Makarov con DKW), cruce,
certificado global truncado y búsqueda por vértices uniforme (solo puede refutar, no certificar).
