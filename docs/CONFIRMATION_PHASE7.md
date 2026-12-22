# Fase 7 — Confirmación (opción A: conjunto OpenML nuevo, con exclusión del corpus de desarrollo)

> **Actualización del 18-12-2026 (fase 8, tras la revisión adversarial interna).** Tres correcciones a este
> informe: (1) la exclusión del corpus de desarrollo fue **incompleta**: 17 de los 180 datasets proceden
> de la misma fuente que uno de él, 14 de ellos verificados fila a fila (desviaciones post hoc D-C5 y D-C6); sin ellos
> las tres hipótesis siguen apoyadas (H3′ 58/66, H5a 50/55, H5b 50/61). (2) **H2 no tenía potencia**: la cota inferior $L(\eta)$ vale 0 en los 543 casos
> escalarmente seguros, de modo que "0/720" no es informativo (no se podía certificar un cambio salvo que la
> heterogeneidad subiera el daño ≈0,13 en $r=0{,}5$, y en $r=0{,}9$ solo con $\eta=0{,}05$ y una subida ≈0,36). (3) "Robusto" coincide en un 97–100 % con
> $\mathrm{UCB}(h(\tfrac12))\le0{,}07$; las caídas en $\eta\ge0{,}15$ con $r=0{,}9$ y en $\eta=0{,}25$ son el **suelo**
> del certificado (independiente de los datos), y los comparadores global y lipschitziano no pueden certificar nada
> por construcción. Las conclusiones de la §5 deben leerse con estas correcciones; ver `paper/main.tex` §9.

*17-12-2026. Protocolo, hipótesis y plan de análisis **congelados** antes de acceder a los datos
(`protocols/CONFIRMATORY_PROTOCOL.md`, `HYPOTHESES.md`, `STATISTICAL_ANALYSIS_PLAN.md`,
`FROZEN_CODE_CONFIRM.sha256`). Todas las desviaciones (`protocols/DEVIATIONS.md`, D-C1…D-C4) son técnicas o de
exclusión de copias, y se registraron **antes** de ver cualquier resultado. Los resultados se publican en el
repositorio tal como salieron. No se ha enviado nada, ni publicado preprint, ni generado DOI.*

## 1. Trazabilidad

| Paso | Commit | Contenido |
|---|---|---|
| Congelación | `87820aa` | protocolo + hipótesis + plan + hashes |
| D-C1 | `67618db` | excluir copias derivadas / renombradas del corpus de Coupled-Harm-BO (por nombre) |
| D-C2 | `1442c55` | excluir copias por contenido (mismas variables y proporciones/cuantiles del objetivo) |
| D-C3 | `8ff45a2`, `5f814f2` | construir cada dataset en un proceso aislado: un fallo nativo cuenta como error de construcción |
| Selección | `results/confirm/manifest_*.json` | 90 + 90 datasets, regla congelada, semilla 20261217 |
| Tablas | `1959b47` | 180 tablas $U[x,r]$ (P1: SVC/exactitud equilibrada; P3: SVR/$R^2$ recortado), 0 errores |
| Episodios | `f710b25` | 3.000 episodios × 2 brazos × 2 centros + 400 de extremos por dataset; **análisis aún no ejecutado** |
| D-C4 | `66ca679` | la primera ejecución del análisis falló al **serializar** (`numpy.bool_`) antes de imprimir nada |
| Análisis | `1f5267b` (`results/confirm/analysis_confirm.json`) | una única ejecución válida del script congelado (hashes verificados) |

`sha256sum -c` de `FROZEN_CODE_CONFIRM.sha256` pasa antes del análisis. Los datos de Coupled-Harm-BO **no** se
usan en esta fase (son de desarrollo).

## 2. Selección (regla congelada, §A del protocolo)

| | Clasificación | Regresión |
|---|---|---|
| Listados activos en OpenML | 7.227 | 7.227 |
| Elegibles por metadatos | 1.759 | 2.011 |
| Tras excluir corpus original y nombres derivados (D-C1) | 828 | 1.595 |
| Una versión por nombre | 708 | 1.383 |
| Examinados en orden aleatorio | 249 | 502 |
| Aceptados | **90** | **90** |
| Duplicados de un dataset ya aceptado | 113 | 15 |
| Copias por contenido de un dataset excluido o del corpus original (D-C2) | 31 | 6 |
| Objetivo no apto / clase minoritaria tras submuestreo | 13 | 380 |
| Error de construcción | 2 (uno nativo, aislado por D-C3) | 11 (10 ARFF disperso, 1 nativo) |

(Cifras de `manifest_*.json`; la fila "duplicados" sigue la regla del corpus original, que aplica a todo el
conjunto.) Con 90 por panel, el número de datasets escalarmente seguros (74/62/67) supera el mínimo de potencia
del plan (≈62).

## 3. Contrastes confirmatorios (Holm al 0,05; binomial exacta unilateral frente a $p_0=0{,}6$)

Robustez certificada = cota superior válida $U(0{,}10)\le\alpha=0{,}10$ en la caja local
$\{\rho:\|\rho-\tfrac12\mathbf 1\|_\infty\le0{,}10\}$ ($q=11$ coordenadas heterogéneas), entre los datasets cuya
decisión escalar en $\rho=\tfrac12$ se certifica segura (UCB de Clopper–Pearson $\le\alpha$, $\gamma=0{,}05$).

| Hipótesis | Panel / brazo | Robustos / seguros | Proporción | $p$ | $p$ Holm | Resultado |
|---|---|---|---|---|---|---|
| **H3′ (primaria)** | Clasificación, mezcla | **66 / 74** | 0,892 | $2{,}7\times10^{-8}$ | $8{,}2\times10^{-8}$ | **Apoyada** |
| H5a (réplica) | Clasificación, ICM 0,5 | 54 / 62 | 0,871 | $2{,}9\times10^{-6}$ | $5{,}9\times10^{-6}$ | **Apoyada** |
| H5b (generalización) | Regresión, mezcla | 56 / 67 | 0,836 | $2{,}8\times10^{-5}$ | $2{,}8\times10^{-5}$ | **Apoyada** |

Piloto de desarrollo: 25/30 (0,83) y 27/30 (0,90). Las proporciones confirmatorias quedan en el mismo rango.

**H2 (descriptiva):** cambios de decisión heterogéneos certificados ($\mathrm{UCB}(h(r))\le\alpha<L(\eta)$ para
algún $\eta\le0{,}25$): **0 de 720** combinaciones (2 paneles × 2 brazos × 2 centros × 90). IC exacto al 95 %:
$[0;\ 0{,}0051]$. **Este resultado no es informativo:** el diseño no tenía potencia (ver la actualización inicial) y las
720 combinaciones no son independientes. *(Se retira la lectura anterior, que lo presentaba como evidencia de rareza.)*

**Lectura correcta.** Cada certificado tiene error $\le\gamma$ por curva, **no** simultáneo entre datasets. Las
hipótesis hablan de la frecuencia de certificados válidos entre datasets: ni siquiera si un 5 % de ellos fuera
falso cambiaría la conclusión (66 − 4 = 62 de 74 sigue siendo 0,84).

## 4. Descriptivos preespecificados (`results/confirm/descriptive_confirm.json`)

El código de esta sección (`experiments/confirm/descriptive_confirm.py`) se escribió **después** del análisis:
los elementos estaban preespecificados en el plan, su implementación no. No hay contrastes.

### 4.1 Por centro y brazo

| Panel, brazo, centro | Seguros / inseguros (de 90) | Robustos entre seguros, η = 0,05 / 0,10 / 0,15 / 0,20 | No concluyentes (0,10) | Global truncado | Comparador lipschitziano |
|---|---|---|---|---|---|
| Clas., mezcla, 0,5 | 74 / 13 | 70 / 66 / 59 / 33 | 8 | 0 | 0 |
| Clas., mezcla, 0,9 | 83 / 5 | 80 / 13 / 0 / 0 | 70 | — | 0 |
| Clas., ICM, 0,5 | 62 / 25 | 57 / 54 / 46 / 29 | 8 | 0 | 0 |
| Clas., ICM, 0,9 | 62 / 23 | 57 / 8 / 0 / 0 | 54 | — | 0 |
| Regr., mezcla, 0,5 | 67 / 19 | 60 / 56 / 49 / 27 | 11 | 0 | 0 |
| Regr., mezcla, 0,9 | 84 / 6 | 74 / 8 / 0 / 0 | 76 | — | 0 |
| Regr., ICM, 0,5 | 55 / 32 | 48 / 48 / 41 / 23 | 7 | 0 | 0 |
| Regr., ICM, 0,9 | 56 / 33 | 48 / 10 / 0 / 0 | 46 | — | 0 |

* Mediana del radio certificado entre seguros: 0,15 con $r=0{,}5$ y 0,05 con $r=0{,}9$ (en $r=0{,}9$ el factor local es
  $\kappa\approx10$, como predijo la fase 6; la caja se recorta a $[0,1]$, de modo que con $\eta\ge0{,}15$ es
  $[0{,}9-\eta,1]$. *Corrección del 18-12-2026: antes decía que la caja "salía" de $[0,1]$, lo que no es exacto.*)
* $\eta=0{,}25$: 0 en todas las filas, **forzado por el suelo del certificado** (0,151 aun sin daño observado).
* **Certificado global truncado** ($d\in\{3,\dots,11\}$): 0 datasets certificados; mediana 1,0. **Comparador
  lipschitziano** ($\mathrm{UCB}+q\eta$): 0. Igual que en el piloto: sin explotar la estructura local, la
  heterogeneidad no se certifica en absoluto.

### 4.2 Comprobación de sanidad $\mathbb E_Q[W]\approx1$

Con $r=0{,}5$ la media empírica de $W$ para la máscara "refrescar todo" tiene mediana 0,94–1,01 (rango
0,53–2,90) y para "mantener todo" 0,96–1,03: correcto. Con $r=0{,}9$ la máscara lejana ($\rho=\mathbf 0$) tiene
mediana 0,05–0,22 y rango hasta 44: las colas pesadas previstas por $\mathbb E[W^2]=v^d$ hacen que esa máscara
**no sea estimable** con 3.000 episodios. No afecta a los contrastes (caja local alrededor de $r$, centro 0,5),
pero confirma que el certificado lejano al centro es inviable.

### 4.3 Exploratorias

**E1** (Fisher unilateral; datasets escalarmente seguros en $r=0{,}5$):

| Panel, brazo | Con cambio entre extremos: robustos / total | Sin cambio: robustos / total | $p$ |
|---|---|---|---|
| Clas., mezcla | 1 / 5 | 65 / 69 | 0,0003 |
| Clas., ICM | 0 / 2 | 54 / 60 | 0,015 |
| Regr., mezcla | 1 / 9 | 55 / 58 | $2\times10^{-7}$ |
| Regr., ICM | 0 / 1 | 48 / 54 | 0,13 |

Reproduce el patrón del piloto (3/6 frente a 25/30): la robustez certificada falta casi solo donde la curva
escalar cruza $\alpha$ entre $\rho=0$ y $\rho=1$. **Advertencia:** esto es en parte geométrico (una curva que
cruza $\alpha$ tiene menos margen cerca de $\tfrac12$), de modo que el certificado sigue sobre todo a la
pendiente escalar; no muestra heterogeneidad "oculta". Sin corrección por multiplicidad.

**H4 retirada (exploratoria):** Spearman($\eta_{\rm cert}$, $\bar M$) = +0,31 ($p=0{,}007$, clasificación,
mezcla), −0,15, +0,17, +0,02 en las demás. El signo no es el que proponía H4 (más solapamiento → menos
robustez); no hay patrón consistente.

## 5. Conclusión (etiquetas: ENUM = datos; CONJ = interpretación)

1. **ENUM.** En 180 datasets de OpenML (al menos 17 no son nuevos respecto al corpus de desarrollo), la robustez
   heterogénea local ($\pm0{,}10$ en 11 coordenadas) de una decisión escalarmente segura se certifica en el
   84–89 % de los casos, en los dos brazos y en clasificación y regresión. Las tres hipótesis confirmatorias
   se apoyan tras Holm.
2. **ENUM.** No se ha certificado ningún cambio de decisión heterogéneo (0/720), pero el diseño no podía
   certificarlos: no dice nada sobre su frecuencia.
3. **ENUM.** Los métodos globales (truncado, lipschitziano) no certifican nada, **por construcción** con estos
   tamaños; no es evidencia a favor del certificado local.
4. **ENUM.** Cuando la cota escalar deja un margen de ≈0,03 ($\mathrm{UCB}\le0{,}07$), se certifica que una heterogeneidad
   de $\pm0{,}10$ no cambia la decisión. Si la heterogeneidad cambia decisiones en los demás casos queda sin responder.
5. Lo que **no** dice: nada sobre cajas grandes ($\eta\ge0{,}25$), centros alejados de la propuesta, ni otros
   optimizadores; la garantía es por curva (no simultánea).
