# Hipótesis confirmatorias — CONGELADAS el 17-12-2026 (ver CONFIRMATORY_PROTOCOL.md)

*Fijadas el 17-12-2026 a partir del piloto de desarrollo (`docs/PILOT_PHASE6.md`), **antes** de acceder a
cualquier dato confirmatorio. Se congelarán (commit + `FROZEN_CODE.sha256`) en cuanto el investigador elija el
conjunto confirmatorio (`DATA_SPLITS.json`). Ningún criterio podrá cambiarse después de ver datos
confirmatorios.*

| | Enunciado | Tipo | Prueba | Justificación del piloto |
|---|---|---|---|---|
| H1 | Separación entre certificación escalar y heterogénea | Matemática | — (Teorema 3, demostrado y en Lean) | — |
| **H3′ (primaria)** | Entre los datasets cuya decisión escalar en $\rho=1/2$ se certifica segura, la proporción con **robustez certificada** en la caja $\eta=0{,}10$ supera $p_0=0{,}6$ (mezcla de transferencia) | Empírica | Binomial exacta unilateral | Piloto 25/30 = 0,83 |
| H5a | Igual que H3′ para ICM 0,5 | Empírica (réplica) | Binomial exacta unilateral | 27/30 = 0,90 |
| H5b | Igual que H3′ en el panel de regresión del conjunto confirmatorio (SVR, mezcla) | Empírica (generalización) | Binomial exacta unilateral | — |
| H2 | Frecuencia de cambios de decisión heterogéneos **certificados** dentro de $\eta\le0{,}25$ (centros 0,5 y 0,9) | **Descriptiva** | IC exacto de Clopper–Pearson, sin contraste | 0/192 combinaciones: sin potencia para afirmarlo |
| H4 | La complejidad se explica por $M$ | **Retirada** del análisis confirmatorio (exploratoria) | Spearman($\eta_{\rm cert}$, $M$) | No se sostiene en el piloto ($\rho\approx+0{,}2$, n.s.) |
| E1 (exploratoria) | La robustez certificada es menor en datasets con cambio de decisión escalar entre $\rho=0$ y $\rho=1$ | Exploratoria | Diferencia de proporciones (Fisher) | 3/6 frente a 25/30 (centro 0,5) |

**Multiplicidad:** Holm al 0,05 sobre {H3′, H5a, H5b}. **Parámetros:** $\alpha=0{,}10$ (daño tolerado),
$\gamma=0{,}05$ (error por certificado), $\delta=0{,}005$ (margen práctico), $\eta\in\{0{,}05;0{,}10;0{,}15;0{,}20;0{,}25\}$
con unión sobre la rejilla, $n=3.000$ episodios por dataset, brazo y centro, $\lambda=r$.
Una garantía del 95 % por curva **no** es simultánea entre datasets. Las hipótesis se refieren a frecuencias
entre datasets de certificados válidos por curva.
