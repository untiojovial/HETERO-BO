# Respuesta a la revisión adversarial interna (Reviewer 2) — 18-12-2026

*Revisión asistida por IA, no revisión externa. Recomendación del revisor: **revisión mayor**. Cada punto se
comprobó de forma independiente antes de aceptarlo (comandos y ficheros indicados). Todos los problemas mayores se
aceptan.*

| # | Objeción | Comprobación propia | Veredicto | Cambio |
|---|---|---|---|---|
| M1 | Thm 2 solo vale para información de costes; con $U$ o trazas se identifica | $P(U{=}0,C_A{=}0,C_B{=}1)$ = 1/12 frente a 1/24 en $\rho=1$ (cálculo manual); Thm 9 con $\lambda=\rho$ | **Aceptado** | Resumen, contribuciones, título de §3 y enunciado reescritos ("cost-level"); nueva Observación 1 (trazas identifican); "políticas de árbol de decisión"; sin par BO con ley idéntica; Lean = curvas de daño |
| M2 | Datos confirmatorios contaminados | `experiments/confirm/overlap_audit.py`: 13 sospechosos (11 documentados + 2 automáticos débiles); 5 nombres en ambos paneles; `thyroid-allbp` aceptado pese a D-C2 | **Aceptado** | Desviación post hoc D-C5, **sustituida por D-C6** (comparación fila a fila: 17 datasets, 5 que ni el revisor ni D-C5 listaban y 2 falsos positivos retirados); sensibilidad: H3′ 58/66, H5a 50/55, H5b 50/61, $p_{\rm Holm}\le2{,}1\times10^{-4}$; "disjoint/new" eliminado; análisis primario intacto |
| M3 | H2 sin potencia | $\max L(\eta)=0$ en los 543 casos seguros; radio Bernstein 0,105/0,132/… en $r=0{,}5$ y >1 en $r=0{,}9$ ($\eta\ge0{,}1$) | **Aceptado** | H2 fuera del resumen; párrafo "H2 had no power"; IC eliminado como evidencia |
| M4 | Robustez ≈ margen escalar; comparadores vacíos | Coincidencia con UCB ≤ 0,07: 98,6 / 100 / 97,0 %; 33/66, 30/54, 30/56 con $\hat h\le0{,}01$ | **Aceptado** | Párrafo "What robust means here"; comparadores declarados vacíos por construcción; $p_0$ elegido por potencia, dicho explícitamente |
| M5 | Suelos del certificado; teoría de solapamiento no usada ($d=q$) | Con daño nulo: 0,017/0,024/0,041/0,078/0,151 ($r=0{,}5$) y 0,024/0,0998/0,179/0,372/0,839 ($r=0{,}9$) | **Aceptado** | Fila "Floor" en la Tabla 4; texto de §6 y §9 corregido ("power limit of the certificate") |
| M6 | Hueco en la prueba del Thm 9 para "todas menos la última" | Argumento revisado: con la traza completa, conservar en la última lectura de $A$ da ley $\delta$ | **Aceptado** (el resultado es cierto) | $\mathcal G_0=\sigma(U,\mathcal T_A|_{S_A})$ en el texto y el suplemento; se declara que ese conjunto no está en Lean |
| M7 | Afirmaciones Lean exageradas | Lectura de `OverlapTheorem.lean`, `Truncation.lean`, `OverlapMoments.lean`, `LowerBound.lean` | **Aceptado** | Columna Lean de la Tabla 1 precisada ("fixed $U$, chrono., all-reads set", "abstract kernel", "algebra only", "harm curve only"); §8 y suplemento S7 reescritos |
| M8 | Novedad exagerada (Guo Cor. 2, Liu Lema 4, Metelli Prop. E.1, Kallus Thm 2, Kuzborskij Lema 2) | Guo Cor. 2 leído en el texto completo (p. 5) | **Aceptado** | Atribuciones añadidas; Thm 10 y certificado (1) como técnica conocida; Thm 11 "estrecho" (en su mundo $\bar D$ tiene varianza $a(1-a)/n$); Thm 13 como tensorización $\chi^2$ |
| M9 | Thm 10 mal enunciado | Ejemplo de sombreado: 9/4 frente a $\prod v=3/2$ en caminos con $M=1$ | **Aceptado** | Enunciado: $E_Q[W_m^2/\prod v]=1$ y $E_Q[W_m^2]\le v_{\max}^d$ |
| m1 | $U$ contiene valores de $X$ del prefijo | Código original: `eta[prefix] = xi[prefix]` | Aceptado | Nota en §2 |
| m2 | "La traza determina $C_A$" | — | Aceptado | "determinado por $U$ y la traza" |
| m3 | Recuento de cobertura | 42 filas × 200 × 2 anchos = 16.800 | Aceptado | 16.800 en local y bilateral; $q\in\{2,3\}$ |
| m4 | Falta $\eta=0{,}25$ en la Tabla 4 | — | Aceptado | Suelo en $\eta=0{,}25$ añadido |
| m5 | Mundos GP con $a$ constante | 88/120 (74 nulos, 3 uno) | Aceptado | §3 y suplemento |
| m6 | "Valdría aunque el 5 % fuera falso" | — | Aceptado | Frase eliminada del artículo |
| m7 | Error conjunto del evento de cambio | — | Parcial | Irrelevante tras M3 (H2 sin potencia); no se reformula |
| m8 | Clase de información del LP | — | Aceptado | "con $r(u)$ conocido para cada $u$" |
| m9 | Matiz de M1 en la lista | — | Aceptado | Incluido |
| m10–11 | Reglas de nombres/contenido; S1/S3 sintéticos | — | Aceptado | D-C5 y suplemento |
| m12 | Makarov *plug-in* 7/157 y 28/157 | `marginal_bounds_p1.json` | Aceptado | Mencionado (no es cota válida) |

## Lo que sobrevivió (según el revisor y comprobado)

Toda el álgebra re-derivada; el Teorema 9 corregido; el truncamiento; el certificado adaptativo de dos etapas; las
pruebas de hipótesis (también sin los datasets contaminados); el orden en git de las desviaciones D-C1…D-C4 antes de
los resultados; Lean sin `sorry` y con axiomas estándar (re-compilado por nosotros el 18-12-2026).

## Consecuencia para el artículo

El artículo queda como **teórico-metodológico con un estudio confirmatorio modesto**: la parte de reutilización es
técnica conocida aplicada con cuidado; las aportaciones más sólidas son los límites de identificación (incluida la
separación costes/trazas), las condiciones exactas de la reutilización con sus contraejemplos, la cota inferior IS
exacta, la dureza con $d=2$ y la disciplina del prerregistro, con sus fallos declarados.
