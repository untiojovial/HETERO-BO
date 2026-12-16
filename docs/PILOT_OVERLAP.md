# Piloto de desarrollo: solapamiento efectivo y certificados en HPO real

**EXPLORATORIO.** Datos ya analizados en Coupled-Harm-BO (panel P1, régimen *nearest*); solo sirven para
decidir el rumbo, nunca como evidencia confirmatoria.

## Diseño

* 12 datasets de P1 elegidos con semilla fija (`20261216`), fuente *nearest* del original.
* Políticas, tablas, estandarización, coste (*simple regret*, consultas 4–15) y $\delta=0{,}005$ congelados de
  `coupled-harm-bo@1016968`, importados sin modificar (verificación SHA-256).
* 3.000 episodios por dataset bajo la propuesta $Q_{1/2}$; $S_A$ = lecturas 4–14 de A (todas menos la última:
  conjunto de parada válido porque el coste ignora el valor de la última lectura); $R=10$, $q=11$.
* Certificados (`experiments/pilot/analyse_pilot.py`), $\gamma=0{,}05$ por curva, radio de Maurer en la
  máscara/vértice fijo y unión sobre las 5 variantes de cada familia:
  * global: $\max_m\hat U^{(d)}_m+\sqrt{2v_R^d\log(5/\gamma)/n}$, $d\in\{3,5,7,9,11\}$;
  * local: $\sup_{\lvert\rho_t-1/2\rvert\le\eta}H\le\max_{\rm vértices}\hat H+\sqrt{2(1+\kappa\eta^2)^{11}\log(5/\gamma)/n}$,
    $\kappa=36/11$, $\eta\in\{0{,}05,\dots,0{,}25\}$.
* Coste: 4 min de reloj en 4 núcleos (≈0,025 s por episodio con BLAS de un hilo).

## Resultados (`results/pilot/pilot_analysis.json`)

| | Transferencia (mezcla) | ICM 0,5 |
|---|---:|---:|
| $M$ medio por dataset: mediana (rango) | 9,2 (5,5–10,1) de 11 | 6,0 (3,8–9,1) de 11 |
| Certificado **global** $\le0{,}10$ | 0/12 (vacío en 11/12) | 0/12 (vacío en 6/12) |
| Certificado **local** $\le0{,}10$, $\eta=0{,}05$ / $0{,}10$ / $0{,}15$ / $0{,}20$ | 10 / 10 / 8 / 0 de 12 | 8 / 8 / 8 / 0 de 12 |
| $\hat h(1/2)\le0{,}10$ (estimación puntual) | 11/12 | 9/12 |

Comprobación de coherencia: las estimaciones IS de los vértices extremos (todo refresco / todo conservación)
son compatibles con $h(0)$ y $h(1)$ del original dentro de su error de muestreo, que es grande (varianza hasta
$v_R^M$).

## Lectura

1. **$d\approx q$ en el brazo que produce los cambios de decisión.** El solapamiento efectivo de la mezcla es
   casi completo; la reducción de dimensión estadística del cubo completo es pequeña. El certificado global no
   es práctico con miles de episodios: confirma el riesgo señalado en la auditoría.
2. **La certificación local sí es práctica.** Con 3.000 episodios (el orden de coste del estudio original),
   la heterogeneidad de amplitud $\pm0{,}10$–$0{,}15$ alrededor de $\rho=1/2$ se certifica a 0,10 en casi todos
   los datasets donde la estimación escalar está por debajo de 0,10. El umbral empírico $\eta\approx0{,}15$
   coincide con la predicción $\eta\lesssim1/\sqrt{\kappa d}\approx0{,}17$ ($d\approx11$).
3. **Implicación para el artículo:** la contribución empírica realista no es "certificar todo el cubo con
   coste dependiente de $d$", sino un **radio de robustez certificable** $\eta\asymp1/\sqrt{\kappa d}$ alrededor
   de los niveles escalares, junto con la imposibilidad (fuera de ese radio la curva escalar no informa) y la
   dureza del cálculo exacto. Las hipótesis H3/H4 deben reformularse en estos términos antes de congelar.

## Limitaciones

12 datasets; una sola semilla de selección; un único centro ($r=1/2$; los centros cerca de 0 o 1 tienen
$\kappa$ grande); sin corrección entre datasets; precisión de los certificados no garantizada.
