# POPPER: adversarial review of HETERO-BO Phases 1–2

Scope: `docs/MATH_PHASE1_2.md`, `docs/PROPOSAL_ERRATA.md`, `src/heterobo/*.py`, `formal/HeteroBO/*.lean`,
`experiments/exact/*.py`, `results/exact/*.json`. Everything below was checked by local computation. I
re-ran `validate_theory.py` (40 worlds, 0 violations) and `counterexamples.py` (output byte-identical to the
committed JSON) with outputs redirected to a scratch directory. `pytest` passes, and `Axioms.lean` reports only
`propext/Classical.choice/Quot.sound`, with no `sorry` or `native_decide`. No repository file was modified
except this report. (`git status` shows uncommitted edits to `importance.py`, `LocalMinimax.lean` and others. I
did not make them.)

## Verdict table

| # | Claim | Attack | Outcome |
|---|---|---|---|
| 1a | Thm 5, default S_A = all reads of A | adaptive trees, revisits, non-uniform P, λ∈{1/4,1/2} | **Survived** |
| 1b | Thm 5 with the "influential reads" refinement (§7.1, errata #14) | per-path influence; value-dependent supersets | **Refuted**: E_Q[DW]≠a_m, including *under*-estimation (anti-conservative) |
| 1c | Thm 6 sandwich L≤a≤U | same worlds as 1b | **Refuted** under 1b (L=5/16 > a=1/4). Holds with the default S_A |
| 2a | a_m² ≤ 2p₀ and its hypotheses in the model | proof check; coordinate dependence | **Survived** (needs coordinates independent given U; true in `gp_realizability`; not verified for the original corpus) |
| 2b | √2 sharp | recomputed p₀=p²(n+1)/(2n) | **Survived** |
| 3a | E_Q[W²] ≤ v^d | martingale argument; 1,920 truncated cases | **Survived** (max ratio exactly 1) |
| 3b | E_Q[W²] ≤ E_Q[v^M] is false (C4) | hand recomputation | **Survived**: 9/4 > 25/12 confirmed |
| 4a | Maurer one-sided certificate is valid | direction, inequality, union bound | **Survived**, but the union bound is **unnecessary** (see B) |
| 4b | "n = ⌈2v^d(q log2+log1/γ)/ε²⌉" as the sample complexity, "2^d/ε term disappears" | simulation of max_m â_m | **Gap**: validity only. Overshoot exceeds ε for d ≥ 20 |
| 5 | U−L = P_m(M>d) | re-run V5; proof | **Survived** (with the default S_A) |
| 6a | MAX-CUT reductions: algebra, d=2, poly size, admissible weights | re-derived both identities by hand | **Survived** (exact decision) |
| 6b | "statistical/computational separation" | approximation window of the reduction | **Gap**: in every instance R_het ∈ [9/32, 5/16] |
| 7 | Same joint law of (C_A,C_B) for every scalar ρ | degree ≤2 polynomial agrees at 5 points; recomputed | **Survived** |
| 8 | Lean statements match the doc | read every statement | **Gap**: Thm 5 [LEAN] and Thm 3 [LEAN] over-claim (see D) |
| 9 | Novelty | literature knowledge | Partly anticipated (see E) |
| 10 | Numbers in the doc vs JSON | all tables, ratios, counts | **Survived** (no mismatch found) |

## A. Counterexample to the "influential shared set" (Thms 5 and 6)

The doc defines S_A as the configurations "whose reference value can affect C_A". The code accepts any
`a_influential(u, hist_A)`, which is a function of A's full history *including values*. The proof (§7.2)
assumes, without saying so, that {T_A = τ} is a cylinder on the S_A coordinates. That assumption fails as soon
as membership in S_A depends on values outside S_A, or on the excluded coordinate's own value. The refinement is
never exercised in `tests/` or `experiments/` (`grep a_influential` finds only `worlds.py`).

```python
from fractions import Fraction as F
from heterobo.worlds import World, fixed_order, uniform_pmf, mask_risks
from heterobo.importance import proposal_moments
A = fixed_order(lambda u: [0, 1], lambda u, v: v[0] * v[1])           # C_A = X0*X1
B = fixed_order(lambda u: [0, 1], lambda u, v: v[0] ^ v[1])           # C_B = Y0 xor Y1
def flip(u, h):   # "can affect C_A" on this path: flipping X_j changes C_A
    x = dict(h); return frozenset(j for j in (0, 1) if ({**x, j: 1-x[j]}[0]*{**x, j: 1-x[j]}[1]) != x[0]*x[1])
w = World([uniform_pmf(2)]*2, {0: F(1)}, A, B, q=2, a_influential=flip)
print(mask_risks(w)[(1,1)], proposal_moments(w, F(1,2))[(1,1)].a_is)   # 1/2  vs  3/8
```

* With C_B = 1{Y=(0,0)}: a_11 = 1/4 but E_Q[DW_11] = 5/16. With depth d=1: L = 5/16 > a = 1/4, so Theorem 6
  fails. E_Q[W]=1 still holds, so the code's normalisation check does not detect the error.
* The C_B = XOR case above gives an **underestimate**, 3/8 < 1/2. A safety certificate built on it would be
  invalid.
* A "conservative superset" whose membership depends on the included value
  (`{0,1} if X1==1 else {0}`) gives a_01 = 1/4 against E_Q[DW] = 1/8. So the claim that including more reads is
  always valid is false in this generality.
* The legitimate structural refinement passes: dropping A's last read when the cost ignores its value gave
  1,280 checks and 0 violations.

**Required condition:** S_A must be a *stopping set*. For each u, membership in S_A and C_A must be
determined by (X_k)_{k∈S_A}, read by a decision tree that reads only S_A.

## B. Maurer certificate: valid, but mis-stated in two directions

1. **The union bound is unnecessary for validity.** Let m* = argmax_m a_m, which is deterministic. Then
   P(a_{m*} > â_{m*} + r) ≤ γ with r = √(2v^d log(1/γ)/n). On the complement,
   R_het ≤ â_{m*} + r ≤ max_m â_m + r. The q log 2 term can therefore be dropped. With q=26 and γ=0.05 the
   claimed n is about 7 times too large, and the headline O(v^d(q+log1/γ)/ε²) is not the right rate for
   validity.
2. **Precision is not controlled.** Maurer bounds only the lower tail. Whether the certificate is close to
   R_het depends on the upper tail of max_m â_m, which is heavy (range 2^d). Simulation: independent shared
   slots, R=3, D≡1 (so a_m=1 for every m), n set to the doc's Maurer n (ε=0.1, γ=0.05), all 2^q masks computed
   exactly:

| q=d | n | max_m â_m − 1 |
|---|---|---|
| 12 | 2.9e5 | 0.072–0.078 |
| 16 | 1.9e6 | 0.078–0.091 |
| 20 | 1.1e7 | 0.099–0.110 |
| 23 | 4.3e7 | 0.110–0.124 |

The certificate overshoots R_het by more than 2ε once d ≥ 20, and the overshoot keeps growing. So "the 2^d/ε
term disappears" holds for the type-I guarantee only, not for sample complexity. Recipe: tensor the per-slot
matrix [[2,0],[1/2,3/2]] over a multinomial histogram of coincidence patterns with P(match)=2/3.

## C. Hardness: correct for exact decisions, but too weak for the separation claim

I re-derived both identities: the estimator gives 3|E|+2cut, and the population model gives
a_m = 1/4 + cut/(16|E|). Both reductions have d ≤ 2, polynomial size, and admissible weights (1/2, 3/2) and
(2, 0). Two limits:

* Because maxcut ≥ |E|/2, every instance satisfies R_het ∈ [9/32, 5/16]. Outputting 0.297 is within 1/64 of
  the true value, so approximating R_het to additive ε ≥ 0.016 is trivial on these instances. The certificate
  works at precision ε (for example 0.1), so a "statistical/computational separation" needs hardness of
  ε-additive approximation. Even with Håstad's 16/17 gap this reduction only reaches about 0.002.
* The estimator case (§8.2.2) is maximisation of a quadratic posiform with nonnegative factors, which is
  classical (Boros–Hammer). Only the admissibility of the weights is new. It should be tagged [CONOCIDO].

## D. Lean vs doc

* `change_of_measure` is the generic telescoping identity for *arbitrary* kernels P, Q. It does not define W_m
  as a product over shared slots only. The step "P = Q at non-shared slots", which is exactly what fails in A,
  is not formalised. The Thm 5 [LEAN] tag, and the claim that the Lean proof "includes the shared/non-shared
  state", overstate what is verified. The same applies to `second_moment_le`: its `hloc` takes "≤ 1 off shared
  slots" as a hypothesis.
* Thm 3 is tagged [LEAN] for "identical scalar law of costs". Lean (`same_scalar_curve`) proves only that the
  harm curves are equal at δ=0. The joint-law claim is [ENUM] only.
* `truncation_sandwich` is three lines of linear arithmetic, and Thm 1's `harm` is defined as the mixture.
  The doc acknowledges both as partial or definitional. The statements are not vacuous, but the [LEAN] tags
  should be narrowed.

## E. Novelty (from my own knowledge; not verified against sources here)

* E_Q[W²] ≤ v^d via per-step sup of the second moment is the same structure as the Rényi-D₂ trajectory bounds
  in Metelli et al. (NeurIPS 2018; JMLR 2020). The failure of the "average-over-states" version is known in
  that literature. Likely anticipated.
* One-sided concentration for nonnegative importance-weighted estimates for safety certification: HCOPE
  (Thomas et al. 2015) and Kuzborskij et al. (2021). Likely partly anticipated.
* Thm 5: per-decision / sequential IS (Precup et al. 2000). The doc already rates this "alto".
* Crossing bound p² ≤ 2p_⊥ and the truncation identity U−L = P_m(M>d): I could not confirm a prior source.
* Product λ=1/2 minimax for d=2: a numerical search over all joint proposals did not beat v² (16/9; 9/4), so it
  survives as stated.

## F. Numerical claims (all matched)

All of these match the JSON or my recomputation:

* Mask tables 1/12, 1/24, 1/8, 1/12; C3 values 2/9, 8/27, 4/45, 16/135; C4 values 9/4, 25/12; C5 values 11/32
  and 5/16.
* GP pilot: 6 of 120 instances with a gap, maximum gap 0.015432 (34/243 vs 0.12449), 0 flips. Seed 17 has
  R_hom = 0.111 > 0.1, consistent.
* Crossing ratio 25/27 = 0.926; check counts 6,000 / 22,800; 2^26−27 = 67,108,837; Clopper–Pearson
  n ≈ 598 (one-sided 95 %).

## Prioritised required fixes

1. **(Critical)** Restate §7.1 and errata #14: S_A must be a stopping set (decided by values inside S_A, with
   C_A measurable with respect to them). Add a guard or test to `World.a_influential`, and add the A
   counterexamples to the test suite. Theorem 6 and the certificate inherit the fix.
2. **(High)** §7.4 and §11: separate validity from precision. Drop q log 2 for the safety certificate (only
   log 1/γ is needed, plus log K for the d-grid). Either withdraw "sample complexity O(v^d(q+log)/ε²)" and
   "2^d/ε disappears", or prove an upper-tail bound (the range term returns).
3. **(High)** §8.2: either prove hardness of ε-additive approximation of R_het at the certificate's ε, or
   remove the "statistical/computational separation" wording. Tag the estimator hardness [CONOCIDO].
4. **(Medium)** Narrow the [LEAN] tags for Thm 5 (generic SIS only), Thm 3 (harm curve, not joint law) and
   Thm 9.1 (local moments assumed).
5. **(Medium)** State explicitly that the crossing bound needs coordinates independent given U, and check this
   for the real corpus (a common CV split shared across configurations would break hypothesis (i)).
6. **(Low)** Cite Metelli et al. and HCOPE next to Thm 9.1 and §7.4.
