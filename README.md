# HETERO-BO

**Beyond Scalar Couplings: Identifiability, Complexity and Efficient Certification of Heterogeneous Harm in
Adaptive Bayesian Optimization** (título provisional).

Investigación independiente que extiende *Coupled-Harm-BO* (manuscrito enviado a JMLR;
[coupled-harm-bo](https://github.com/untiojovial/coupled-harm-bo) @ `1016968`, no modificado) del acoplamiento
escalar $\rho\in[0,1]$ al acoplamiento heterogéneo $\boldsymbol\rho\in[0,1]^q$.

## Estado (fases 0–8, 22-12-2026)

| Resultado | Estado |
|---|---|
| Representación multiafín, extremos en vértices, restricción diagonal | Demostrado + Lean (clásico, no se reivindica) |
| No identificabilidad: misma ley escalar conjunta de costes, distinta seguridad heterogénea | Demostrado + enumeración (Lean: curvas de daño y decisión); solo información de **costes**: con trazas sí se identifica |
| Brecha $R_{\rm het}>R_{\rm hom}$ con GP-EI/transferencia archivados | Enumeración exacta: 5 % de 120 micro-mundos, máx. 0,0154 |
| Cota de cruce $R_{\rm het}\le\sqrt{2p_0}$, $\sqrt2$ óptimo | Demostrado + Lean |
| **Fase 2 (identificación):** Makarov agudo en la clase realizable; intercambio y asimetría (multi-máscara, aguda); LP con curva escalar no agudo; cotas marginales vacías en P1 | Demostrado + Lean (núcleos) + enumeración — `docs/IDENTIFICATION_PHASE2.md` |
| Identidad de reutilización por solapamiento (adaptativa, con parada) | Técnica conocida (IS secuencial), condiciones exactas propias; demostrado + Lean (información común fija, máscaras cronológicas, conjunto por defecto) + 6.000 comprobaciones exactas |
| **Fase 8 (publicación, no enviado):** manuscrito JMLR + suplemento (`paper/`), auditorías, informe de defensa; la revisión adversarial interna (revisión mayor) obligó a acotar afirmaciones: Thm 2 solo para información de costes, al menos 17/180 datasets solapados (D-C6), H2 sin potencia | `paper/`, `paper/reviewer_2_response.md` |
| **Fase 7 (confirmación, opción A):** 90 + 90 datasets OpenML nuevos; H3′ 66/74, H5a 54/62, H5b 56/67 robustos a ±0,10 (todas apoyadas, Holm; ≈ margen escalar de 0,03); H2 (0/720) sin potencia, no informativa | `docs/CONFIRMATION_PHASE7.md`, `results/confirm/` |
| **Fase 6 (piloto):** certificado local adaptativo; robustez a ±0,10 certificada en el 83–90 % de los datasets escalarmente seguros de P1; 0 cambios heterogéneos certificados; hipótesis confirmatorias fijadas (congeladas antes de la fase 7) | `docs/PILOT_PHASE6.md`, `protocols/HYPOTHESES.md` |
| **Fase 5 (implementación):** canal `certificates.py` + CLI `heterobo-certify`; cobertura 0 fallos en 8.400 certificados por tipo sobre 21 mundos exactos | `docs/IMPLEMENTATION_PHASE5.md` |
| **Fase 4 (complejidad):** $v^d$ óptimo para IS (cota inferior, Lean); precisión de dos lados; eliminación de variables $O(F2^{w+1})$; escalabilidad | `docs/COMPLEXITY_PHASE4.md` |
| **Fase 3 (reutilización):** una muestra para máscaras cronológicas, espaciales y adaptativas; ablaciones; validación con políticas reales | `docs/REUSE_PHASE3.md` |
| Minimax $\lambda^*=1/2$, $V^*=2/(1+P(x))$ | Demostrado + Lean |
| $\mathbb E_Q[W^2]\le v^d$; la sustitución $\mathbb E[v^M]$ es falsa | Demostrado + Lean; contraejemplo exacto |
| Certificado superior válido sin término de rango ni unión sobre máscaras (Maurer en la máscara fija) | Demostrado (validez; la precisión no está garantizada) |
| Certificación local en caja de semiancho $\eta\lesssim1/\sqrt{\kappa d}$ con $n=O(\log(1/\gamma)/\varepsilon^2)$ | Demostrado + Lean (factor local) + identidades exactas |
| Truncamiento: $U-L=\mathbb P_m(M>d)$ | Demostrado; 22.800 comprobaciones exactas |
| Cálculo exacto NP-difícil con solapamiento $d=2$ | Demostrado (reducciones MAX-CUT verificadas); la aproximación a precisión constante queda abierta |
| Revisión adversarial interna (POPPER, IA; no sustituye a revisión humana) | `audits/POPPER_report.md`; un fallo real (conjunto compartido no de parada) corregido |
| Piloto exploratorio en HPO real (12 datasets de P1) | Certificado global 0/12; local ±0,10 alrededor de ρ=½: 10/12 (mezcla), 8/12 (ICM) — `docs/PILOT_OVERLAP.md` |
| Decisión | **GO condicionado** tras la fase 8 (artículo de alcance acotado); **nada enviado, sin preprint ni DOI** — ver `docs/GO_NO_GO_PHASES_0_2.md` |

Documento principal: **[`docs/MATH_PHASE1_2.md`](docs/MATH_PHASE1_2.md)**. Errores de la propuesta:
[`docs/PROPOSAL_ERRATA.md`](docs/PROPOSAL_ERRATA.md). Auditoría del trabajo original:
[`docs/ORIGINAL_RESEARCH_AUDIT.md`](docs/ORIGINAL_RESEARCH_AUDIT.md). Prioridad:
[`literature/priority_audit.md`](literature/priority_audit.md).

## Estructura

```
src/heterobo/      motor exacto (racional) y métodos: masks, worlds, importance, coupling, partial_bounds,
                   moments, concentration, branch_bound, complexity, hardness, identifiability, trajectories,
                   reuse, realizability, certificates, simulate, cli
experiments/       exact/ (mundos exactos), pilot/ (desarrollo), confirm/ (estudio preregistrado y auditorías post hoc)
results/           salidas JSON de cada estudio
paper/             manuscrito, suplemento, informe de defensa y auditorías (nada enviado)
formal/HeteroBO/   Lean 4.19 + Mathlib v4.19.0 (lake build; Axioms.lean imprime los axiomas)
reference/         manifiesto y adaptador con verificación SHA-256 del código upstream
docs/ literature/ protocols/ audits/
```

No se crearon los módulos `factor_graph`, `sensitivity`, `acquisition` ni `optimizer` del §17 del encargo: su función
está en `complexity.py` y `certificates.py`, o se descartó (la extensión a un optimizador, §15, queda fuera del alcance).

## Reproducción

```bash
uv venv --python 3.12 .venv && . .venv/bin/activate
uv pip install -r requirements-lock.txt && uv pip install -e .
pytest                                   # pruebas unitarias e Hypothesis
mypy                                     # tipado estricto
python experiments/exact/validate_theory.py 300
python experiments/exact/counterexamples.py
HETEROBO_UPSTREAM=/ruta/a/coupled-harm-bo python experiments/exact/gp_realizability.py --seeds 120 --q 3 --N 10
cd formal && lake build                  # Lean 4.19.0; Mathlib v4.19.0
```

`gp_realizability.py` necesita un checkout de `coupled-harm-bo` en `1016968`; el adaptador comprueba las
huellas antes de importar.

## Licencia

Código: Apache-2.0. Documentación: CC BY 4.0.
