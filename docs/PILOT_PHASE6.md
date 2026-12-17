# Fase 6 — Piloto: utilidad y fenómeno

*17-12-2026. Criterio de la tabla GO/NO-GO (§24): "Evidencia de utilidad o fenómeno científico relevante".*

**Todo lo de este documento es EXPLORATORIO**: usa datos de desarrollo ya analizados en Coupled-Harm-BO (panel
P1, régimen *nearest*, políticas y tablas congeladas importadas sin modificar). Sirve para fijar las
hipótesis, no para confirmarlas. Error $\gamma=0{,}05$ por certificado, sin corrección entre datasets.

---

## P.1 Menos conservadurismo sin perder validez: certificado local adaptativo [DEM][ENUM]

El radio del certificado local usaba el segundo momento de peor caso $(1+\kappa\eta^2)^d$, pero con daño raro
el real, $\mathbb E[DW^2]$, es mucho menor.

**Proposición P.1.** Con $Y=DW_{\boldsymbol\rho}^2\ge0$ y $\mathbb E[Y^2]\le\mathbb E[W^4]\le m_4^d$, donde
$$m_4(\pi,r,\rho)=\frac{(\rho+(1-\rho)\pi)^4}{(r+(1-r)\pi)^3}+\frac{(1-\rho)^4(1-\pi)}{(1-r)^3}$$
es el cuarto momento local, que se acota igual que en §7.3 y se ha verificado exactamente en 500 casos:
$$\hat s^2=\min\Big\{(1+\kappa\eta^2)^d,\ \max_{\rm vértices}\overline{DW^2}+\sqrt{2m_4^d\log(2K/\gamma)/n}\Big\}$$
acota $\mathbb E[DW_{\boldsymbol\rho^*}^2]$ en el vértice maximizador fijo con probabilidad $\ge1-\gamma/2$
(Maurer sobre $Y$). Entonces $U=\max_{\rm vértices}\hat H+\sqrt{2\hat s^2\log(2K/\gamma)/n}$ es válido con
probabilidad $\ge1-\gamma$ (unión de los dos eventos). Esto vale aunque $\hat s^2$ sea aleatorio: en la
intersección de ambos eventos, $\mu\le\bar X+\sqrt{2\,\mathbb E[X^2]L/n}\le\bar X+\sqrt{2\hat s^2L/n}$. □

**Validación de la cobertura** (`experiments/exact/coverage_adaptive.py`): 21 mundos exactos × 200 repeticiones
× 3 anchos × $n\in\{300,3000\}$ = 25.200 certificados, **0 fallos**. Ajuste mediano 0,04 / 0,02 en esos
mundos, con daño frecuente. En datos reales (daño raro), con $\eta=0{,}10$, $U$ pasa de 0,080 a 0,041
(`openml-1111`, mezcla).

**Pesos para cualquier centro $r=\lambda$** (`Records.from_coincidences(..., lam)`): coinciden exactamente con
el motor racional para $\lambda\in\{0{,}1;0{,}5;0{,}9\}$ (test).

## P.2 Muestra aleatoria de P1 (36 datasets, centro $r=1/2$; `results/pilot36/phase6_analysis.json`)

| | Mezcla | ICM 0,5 |
|---|---:|---:|
| $M$ mediano (de 11) | 8,3 | 6,0 |
| Decisión escalar en $\rho=1/2$ certificada segura / insegura (CP, $\alpha=0{,}10$) | 30 / 5 | 30 / 5 |
| **Robustez certificada** entre los escalarmente seguros: $\eta=0{,}05$ / 0,10 / 0,15 / 0,20 / 0,25 | 28 / **25** / 23 / 9 / 0 de 30 | 27 / **27** / 24 / 11 / 0 de 30 |
| Cambios de decisión certificados ($\mathrm{UCB}(h(1/2))\le\alpha<L(\eta)$) | 0 | 0 |
| Certificado global (todo el cubo) $\le\alpha$ | 0 | 0 |
| Comparador: escalar + protección lipschitziana ($\mathrm{UCB}+q\eta$) $\le\alpha$ | 0 | 0 |
| Spearman($\eta_{\rm cert}$, $M$) | +0,17 (p = 0,37) | +0,20 (p = 0,30) |

## P.3 Otros centros y datasets con cambio de decisión en el JMLR

Centros $r\in\{0{,}1;0{,}9\}$ (12 datasets aleatorios; `results/pilot_r01`, `results/pilot_r09`) y 12 de los 24
datasets de P1 donde el JMLR certificó un cambio de decisión para la mezcla (`results/pilot_flip_r*`):

| Conjunto | Centro | Escalar seguro / inseguro | Robusto a ±0,05 / ±0,10 (entre seguros) | Cambios certificados |
|---|---|---|---|---|
| Aleatorio | 0,9 | 11 / 1 | 11 / 3 de 11 | 0 |
| Aleatorio | 0,1 | 11 / 1 | 11 / 10 de 11 | 0 |
| Con cambio en el JMLR | 0,9 | 11 / 1 | 9 / **0** de 11 | 0 |
| Con cambio en el JMLR | 0,5 | 6 / 4 | 6 / **3** de 6 | 0 |
| Con cambio en el JMLR | 0,1 | 3 / 6 | 0 / 0 de 3 | 0 |

(Datos de la mezcla; ICM, en los JSON.) Cerca del mundo compartido ($r=0{,}9$) el factor es $\kappa\approx10$
y el radio certificable cae a ≈0,05, como predice §7.7.

## P.4 Lectura

1. **Utilidad (sí).** Con un presupuesto del orden del estudio original (3.000 episodios), el certificado local
   adaptativo certifica que la decisión escalar en $\rho=1/2$ resiste heterogeneidad de ±0,10 en el 83 %
   (mezcla) y el 90 % (ICM) de los datasets escalarmente seguros. Ningún comparador válido certifica nada.
2. **Fenómeno (matizado).** No se observa **ningún** cambio de decisión heterogéneo **certificado** (0 en 192
   combinaciones dataset × centro × brazo). Sí se observa que **la robustez certificable es mucho menor donde la
   curva escalar es empinada**: en los datasets con cambio de decisión en el JMLR, ±0,10 solo se certifica en
   3/6 (centro ½) y 0/11 (centro 0,9). Es una advertencia práctica: justo donde el acoplamiento importa, la
   conclusión escalar es frágil frente a la heterogeneidad. Pero no está demostrado que cambie.
3. **Dimensión efectiva (no).** Dentro de un diseño, $M$ no explica el radio certificado ni la anchura: domina
   la rareza del daño (certificado adaptativo). H4 no se sostiene y se retira del análisis confirmatorio; queda
   como exploratoria.
4. **El cubo completo sigue siendo inaccesible** con presupuestos realistas (0 certificaciones globales).

## P.5 Decisión de la fase 6

**GO por utilidad**, con hipótesis reformuladas (ver `protocols/HYPOTHESES.md`): la principal es la de
robustez certificable (H3′). El "fenómeno" se registra como descriptivo (H2), porque el piloto no da potencia
para afirmarlo.

El conjunto confirmatorio **debe ser nuevo**: es una decisión del investigador (opciones en
`protocols/DATA_SPLITS.json`). El protocolo se congelará cuando se elija.
