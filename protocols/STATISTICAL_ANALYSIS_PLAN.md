# Plan de análisis estadístico — CONGELADO el 17-12-2026 (implementado en experiments/confirm/analyse_confirm.py)

## Por dataset, brazo y centro $r$
1. 3.000 episodios bajo la propuesta de solapamiento con $\lambda=r$ (semillas `seed_of("hetero-confirm-l<λ>", panel, dataset, episodio)`, paneles C1 y C3).
2. Decisión escalar en $\rho=r$: cotas unilaterales de Clopper–Pearson de $h(r)$ (la propuesta tiene la ley del acoplamiento homogéneo en $r$), $\gamma=0{,}05$ cada lado.
3. Certificado local adaptativo (`certificates.box_certificate(..., pis=[1/R])`): $U(\eta)$ válido y $[L(\eta),U(\eta)]$ de dos lados.
4. Robustez certificada en $\eta$: $U(\eta)\le\alpha$. Cambio de decisión certificado: $\mathrm{UCB}(h(r))\le\alpha<L(\eta)$.
5. Certificado global truncado ($d\in\{3,5,7,9,11\}$, o $\{\lfloor q/4\rfloor,\dots,q\}$ si cambia $q$): se reporta.

## Entre datasets
* **H3′, H5a, H5b:** $X$ = número de datasets escalarmente seguros con robustez certificada a $\eta=0{,}10$,
  $N$ = número de datasets escalarmente seguros; binomial exacta unilateral frente a $p_0=0{,}6$; Holm al 0,05.
* **H2:** proporción de cambios certificados con IC exacto al 95 %.
* **E1** y análisis por centro ($r=0{,}9$): descriptivos.

## Potencia (desde el piloto, $p=0{,}83$)
Binomial exacta, nivel de Holm más estricto 0,0167: con $N_{\rm seguros}=40/60/80$ la potencia es
0,87/0,96/0,99 frente a $p_0=0{,}6$ (con $p_0=0{,}7$: 0,30/0,56/0,72). **Tamaño mínimo recomendado: ≥ 75
datasets por panel** (≈ 83 % escalarmente seguros ⇒ $N_{\rm seguros}\approx62$).

## Extremos (E1)
400 episodios a ρ = 0 y ρ = 1 (refresco por configuración, como el original); cambio escalar si
$\hat h(0)>\alpha\ge\hat h(1)$.

## Reglas
* Exclusiones: solo por fallo técnico al generar tablas o $f$ constante (como en el original), con motivo.
* Comprobaciones de sanidad: $\mathbb E_Q[W]$ empírico ≈ 1 (se reporta); reproducción de la regresión del piloto.
* Ningún criterio se cambia tras ver datos confirmatorios; desviaciones en `DEVIATIONS.md`.
