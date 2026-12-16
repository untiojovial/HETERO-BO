# Reutilización y solapamiento con trabajos anteriores

## 1. Código reutilizado

| Elemento | Origen | Forma | Licencia |
|---|---|---|---|
| `AdaptiveTransfer`, `Source`, `FixedICM`, `ExactGP` | `coupled-harm-bo/reference/` (snapshot de axisforge-bo 0.2.0) @ `1016968` | Importación de solo lectura vía `reference/adapters/upstream.py`, tras verificar SHA-256 (`reference/upstream_manifest.json`) | Apache-2.0 |
| Reglas de estandarización, ruido y coste *simple regret* | `coupled-harm-bo/coupling_paper/study/episodes.py` | Reimplementadas en `experiments/exact/gp_realizability.py` siguiendo el original; se declara la diferencia: catálogo 1-D de 10 puntos, $R=3$, prefijo de 1 consulta, ruido estimado con la amplitud entre réplicas | Apache-2.0 |
| Convenciones Lean (4.19.0, Mathlib v4.19.0) | `BO_CHARGE_BATTERY/formal`, `PRISM-BO/formal`, `NEW_BO_IDEA/formal` | Misma versión de cadena; ningún fichero copiado | — |

No se ha reimplementado AxisForgeBO. El motor exacto (`worlds.py`) es nuevo; su semántica de ranuras
cronológicas coincide con `phase5/trees.py::run_chrono` del original, lo que se declara aquí.

## 2. Solapamiento científico con Coupled-Harm-BO

| Concepto | Coupled-Harm-BO | HETERO-BO |
|---|---|---|
| Refresco Bonami–Beckner, prefijo, $q=T-p-1$ | Definidos y demostrados | Se citan y reutilizan |
| Monedas cronológicas y estratos $a_k$ | Usados en la prueba del Teorema de Bernstein | Los $b_k$ de HETERO-BO **son** los $a_k$ del JMLR |
| Disjoint channels / sombreado | Proposiciones | Se usan como casos límite; el solapamiento efectivo generaliza el caso disjunto de forma cuantitativa |
| Lema de M | $\lvert h(\rho)-h(0)\rvert\le\mathbb E_0[1-(1-\rho)^M]$ | Distinto objeto: aquí $M$ cuenta revelaciones compartidas influyentes (concordantes o no) y entra en un cambio de medida, no en una cota de desplazamiento. Debe citarse como antecedente propio |
| Makarov | Diagnóstico auxiliar | Se usa para dominar la cota de cruce |
| Banda de Bernstein | Certificación sobre $[0,1]$ | Se mantiene como comparador escalar |

**Nuevo en HETERO-BO** (sujeto a la auditoría de prioridad, `literature/priority_audit.md`): modelo
$\boldsymbol\rho\in[0,1]^q$; no identificabilidad por la evaluación escalar (incluida la ley conjunta);
cota de cruce y su optimalidad; identidad de reutilización por solapamiento con pesos marginalizados;
cota $v^d$ y refutación de la sustitución ingenua; certificado superior por Maurer sin término de rango;
truncamiento; dureza con $d=2$; no equivalencia cronológico/espacial.

## 3. Datos

Las tablas HPO y los episodios de Coupled-Harm-BO son **datos ya analizados**: en HETERO-BO solo servirán
para desarrollo, comparación retrospectiva y escalabilidad. La confirmación exigirá un conjunto nuevo
(`protocols/DATA_SPLITS.json`).

## 4. Atribución

Toda figura, número o afirmación que proceda del original citará el manuscrito enviado a JMLR y el
repositorio `coupled-harm-bo` en la revisión fijada.
