# Evaluación de novedad (fase 8)

*Basada en `literature/priority_audit.md` (fase 0, nivel de resumen) y, en esta fase, en la **lectura del texto
completo** de seis artículos de riesgo alto descargados de arXiv (18-12-2026) y en la consulta de los pasajes
pertinentes de otros dos (Jiang y Li 2016; Guo et al. 2017). Las citas con número de teorema y
página proceden de esa lectura. Revisión asistida por IA; no sustituye a la revisión de un experto humano.*

## Veredicto global

**Contribución diferenciable como teoría de identificación y complejidad de la certificación bajo acoplamiento
heterogéneo**, con un estudio confirmatorio preregistrado. **No** es un nuevo optimizador ni un nuevo estimador de
muestreo de importancia: las herramientas (representación multiafín, mezcla defensiva, IS secuencial, cola inferior
de Maurer, eliminación de variables) son conocidas y se atribuyen.

## Por afirmación

| Afirmación | Antecedente más cercano (texto completo leído salvo indicación) | Veredicto |
|---|---|---|
| Representación multiafín, vértices | Rosenberg 1972; Boros–Hammer 2002 (no leído completo) | **Conocido**: lema atribuido |
| Diagonal = medias por estrato | Samaniego 1985 / Boland 2001 (fórmula de la firma), Marichal et al. 2011, ec. (2)–(3) p. 2; Thm 4 p. 4 ("si y solo si intercambiables") | **Conocido**: atribuido |
| No identificabilidad con **ley conjunta escalar idéntica** (solo costes), realizable con políticas de árbol de decisión | Kallus 2022, Thms 1–3 p. 4 | Nuevo como construcción; **alcance limitado**: con $U$ o trazas registradas sí se identifica (Observación 1 del artículo) |
| Makarov agudo en la clase realizable | Makarov 1981; Kallus 2022 Lema 4 y **Teorema 2** (cota aguda condicional en covariables) | Cota condicional **conocida**; realizabilidad nueva pero sencilla (construcción por bloques) |
| Cota de cruce, $\sqrt2$ óptimo | No encontrada; dominada por Makarov | Elemental, posible folclore (riesgo medio) |
| Intercambio y asimetría (multi-máscara) | No encontrados | Nuevo (riesgo bajo-medio) |
| Identidad de cambio de medida | Rowland et al. 2020, Prop. 3.1 (ec. 6–7, p. 3: cancelación de factores comunes), Prop. 4.2 p. 5 (Rao–Blackwell); Liu et al. 2020 §4 | **Parcialmente anticipado**: identidad = IS secuencial; la **moneda latente** de conservar/refrescar y la condición de conjunto de parada no aparecen |
| $\mathbb E_Q[W^2]\le v^d$ | Metelli et al. 2018, Prop. E.1 p. 24; Liu et al. 2020, Lema 4 p. 14; Cortes et al. 2010; **Guo et al. 2017, Corolario 2** ("solo cuentan los pasos que cambian; la varianza se vuelve independiente del horizonte") | **Anticipado**: técnica conocida aplicada a este marco |
| $\lambda=1/2$ minimax, valor $2/(1+\pi)$ | Hesterberg 1995 (dispositivo; no leído completo) | Dispositivo conocido; optimalidad minimax elemental |
| La sustitución ingenua $\mathbb E_Q[v^M]$ es falsa | No encontrado | Nuevo (contraejemplo) |
| Cota inferior $\max_m\mathbb E[W_m^2]\ge(2/(1+\pi))^d$ para **toda** propuesta adaptativa | Guo et al. 2017, Thms 1–2 ($\Omega(2^H)$ para una política de comportamiento fija); Liu et al. 2020 Thm 4 (asintótica, ergódica); Jiang–Li 2016 Thm 2 (Cramér–Rao, árboles) | **Nuevo tal como se enuncia** (constante exacta, máximo sobre objetivos, propuestas adaptativas); riesgo medio de ser visto como "tensorización" |
| Truncamiento predecible | Parada opcional (clásico) | Herramienta clásica; aplicación nueva |
| Certificado unilateral sin rango y **sin unión sobre máscaras** | Maurer 2003; Kuzborskij et al. 2021 Lema 2 p. 15 (usan unión sobre $N$ candidatos, p. 9) | Desigualdad **conocida**; el argumento del maximizador fijo es una observación de una línea (no se reivindica) |
| Caja local $(1+\kappa\eta^2)^d$, radio $(\kappa d)^{-1/2}$ | tensorización de $\chi^2$ (Metelli 2018 Prop. E.1; literatura de tamaño muestral en IS, no leída) | Técnica conocida; nuevo solo en este marco |
| Certificado adaptativo de dos etapas (cuarto momento) | No encontrado | Nuevo (riesgo medio) |
| NP-difícil con $d=2$ realizable | Boros–Hammer 2002 (PBO general) | Restricción realizable con $d=2$ **nueva** |
| Eliminación de variables $O(F2^{w+1})$ | Dechter 1999 | **Conocido** |
| Estudio confirmatorio | Pérez González 2026 (homogéneo, en revisión en JMLR) | Datos mayoritariamente nuevos (al menos 17/180 solapan con el corpus de desarrollo, D-C6); poca información: H2 sin potencia, robustez ≈ margen escalar |

## Tras la revisión adversarial interna (`reviewer_2_report.md`)

El revisor recomendó **revisión mayor**. Se aceptaron todos los problemas mayores (M1–M9) y el artículo se reescribió
en consecuencia (ver `reviewer_2_response.md`). La parte de reutilización/estadística queda como **técnica conocida
aplicada a un marco nuevo**; las aportaciones más defendibles son la separación información de costes / trazas, los
límites de identificación (Makarov realizable, restricciones multi-máscara, LP no agudo), el conjunto de parada con
sus contraejemplos, la cota inferior IS exacta (estrecha), la dureza con $d=2$ y la honestidad del estudio
preregistrado.

## Riesgos editoriales

1. Un revisor puede leer las piezas de IS como "renombrar técnicas conocidas". Defensa: el artículo las atribuye y
   reivindica la **estructura** (qué difiere entre máscaras, conjunto de parada, moneda marginalizada, cota inferior
   con constante exacta) y la **teoría de identificación** que no depende de IS.
2. El resultado empírico es "no pasa nada" (robustez, 0 cambios). Es informativo, pero reduce el atractivo para
   sedes que buscan un método con ventaja.
3. Dependencia del manuscrito en revisión (Pérez González 2026): hay que declararla y explicar la diferencia.

## Pendiente antes de enviar

* Leer los textos completos de Hesterberg (1995), Owen–Zhou (2000), Maurer (2003), Makarov (1981), Frank et al.
  (1987), Boros–Hammer (2002) y anotar teorema y página.
* Búsqueda en bases bibliográficas (Scholar, MathSciNet) de "coupling", "common random numbers", "harm",
  "identification" con heterogeneidad; no hecha en esta sesión.
