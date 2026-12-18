# Reviewer 2 report (POPPER = adversarial falsifier; EDITOR = novelty/scope)

> **This is an AI-assisted internal review, not external peer review.** It was produced by an AI agent with
> read-only access to the repository (code, Lean sources, results, protocols, git history) and to the full
> texts of eight related papers. It does not replace review by independent human experts. Date: 2026-12-18.

Manuscript: `paper/main.tex`, `paper/supplement.tex` (draft, commit `9f17c1f`). Theorem numbers below follow
the compiled numbering (`paper/main.aux`): Lemma 1, Thm 2 (non-identifiability), Props 3–7, Thm 9 (change of
measure), Thm 10 ($v^d$), Thm 11 (IS lower bound), Thm 12 (truncation), Thm 13 (box), Thm 14 (hardness).
Independent check scripts I wrote are in `/tmp/claude-0/s/493544720054/scratchpad/r2/`.

---

## 1. Summary of the submission

The paper studies harm $H(\boldsymbol\rho)=\P(C_B-C_A>\delta)$ when an experimenter shares randomness between
two adaptive optimizers with slot-dependent probabilities $\rho_t$. It claims: (i) the family of joint cost
laws over all scalar levels does not identify $R_{\rm het}=\max_m a_m$ (realizable counterexample, Thm 2);
(ii) marginal (Makarov) bounds are sharp in the realizable class and a linear program using the scalar curve
is not sharp (Props 4–7); (iii) one sample from a defensive mixture reweights to every predictable mask
(Thm 9), with second moment $\le v^d$ (Thm 10), matched by a lower bound for per-revelation IS (Thm 11),
truncation removing overlap assumptions (Thm 12) and a local box certificate with $d$-free sample size for
half-width $\eta\lesssim(\kappa d)^{-1/2}$ (Thm 13); (iv) exact maximization is NP-hard with $d=2$ (Thm 14) and
solvable by variable elimination; (v) Lean 4 formalization of "central steps"; (vi) a preregistered study on
"180 new OpenML datasets" in which 84–89 % of scalar-safe decisions were certified robust at $\eta=0.10$ and
0/720 heterogeneous flips were certified.

## 2. Recommendation: **Major revision** (reject in the current form)

The algebra I checked is correct and the numbers in the paper match the committed JSON. But: (a) the headline
impossibility depends on an observation model that hides information the experimenter always has, and the
paper's own Thm 9 identifies $a_m$ from scalar-coupling samples; (b) the confirmatory sample is **not**
disjoint from the development corpus, contrary to the text and to the authors' own deviation D-C2; (c) the
null result H2 (0/720 flips) had essentially zero power by construction and is reported with a misleading
interval; (d) both comparators are vacuous by construction; (e) the empirical box certificate does not use
the overlap theory at all ($d=q$), and its declining "robustness" with $\eta$ and at $r=0.9$ is a floor of the
certificate, not a property of the data; (f) several Lean claims are stronger than the Lean statements;
(g) most of the reuse/statistical machinery is partially anticipated (Guo et al. Cor. 2, Liu et al. Lemma 4,
Metelli et al. Prop. E.1, Kallus Thm 2). Each is fixable, but together they change what the paper can claim.

---

## 3. Major issues

### M1. The non-identifiability (Thm 2) is an artifact of observing only $(C_A,C_B)$; the paper's own Thm 9 contradicts the abstract's wording
* **Where.** Abstract ("so no procedure based on scalar experiments decides correctly in both");
  Contributions bullet 1 ("any decision based on scalar experiments"); Thm 2(3); Sec. 4 conclusion.
* **Why it is weak.** "Scalar evaluation" is defined as the family of joint laws of $(C_A,C_B)$ only. But
  (1) $U$ is by definition the shared, observed initial design; the law of $(U,C_A,C_B)$ already differs
  between the two worlds at every $\rho>0$; Sec. 4 itself conditions on $U$. (2) In the prefix-free variant,
  the logged traces (which coordinate $B$ read, and its value) differ trivially (World 2 reads private
  coordinates). (3) Most importantly, the paper shows that the proposal $Q_\lambda$ **is the scalar
  coupling at $\rho=\lambda$** ("the proposal has the law of the scalar coupling at $r$", Sec. 9 and Practical
  recommendation), and Thm 9 recovers every $a_m$ from it using only $A$'s trace and $B$'s revealed values.
  So scalar experiments with logged traces (or logged coins: $\P_\rho(D=1\mid M=m)=a_m$) identify
  $R_{\rm het}$. The theorem is correct but says only that a *cost-only summary* is insufficient.
* **Evidence.** `scratchpad/r2/c1.py` (exact Fractions): joint law of $(C_A,C_B)$ equal at
  $\rho\in\{0,\frac14,\frac12,\frac34,1\}$; joint law of $(U,C_A,C_B)$ **unequal** at every $\rho>0$
  (e.g. at $\rho=1$, $\P(U{=}0,C_A{=}0,C_B{=}1)=1/12$ in World 1 vs $1/24$ in World 2).
  `scratchpad/r2/c3.py` reproduces the prefix-free values ($2/9, 4/27, 8/27$; $4/45, 16/135$).
* **Also.** "Realizability by adaptive optimizers with identical joint scalar law" is claimed as the novelty,
  but both constructions are fixed-order reads with value-threshold costs; the GP study (Supp. S2.3) only
  shows $R_{\rm het}>R_{\rm hom}$ in 6/120 worlds (88/120 of which have constant $a$, 74 identically 0), never
  an identical-joint-law pair. Lean (`NonIdentifiability.lean`) proves equality of the **harm curve**
  (`same_scalar_curve`), not of the joint law; `no_curve_based_decision` is about decisions based on $h$.
* **Fix.** State the result as "the cost-level scalar evaluation $\{\mathcal L_\rho(C_A,C_B)\}$ does not
  identify ..., whereas scalar-coupling samples with traces do (Thm 9)". Remove "no procedure based on scalar
  experiments". Replace "adaptive optimizers" by "decision-tree policies" or exhibit a GP/BO pair with
  identical joint law.

### M2. Confirmatory data are contaminated by the development corpus (claim "disjoint" is false)
* **Where.** Abstract ("180 new OpenML datasets"); Sec. 9.2 Data ("disjoint from the development corpus";
  D-C1/D-C2 "tightened the exclusion of copies").
* **Evidence** (manifests `results/confirm/manifest_*.json` vs upstream
  `coupling_paper/phase2/results/corpus_manifest*.json`; matched by rows, features and fingerprint):

  | Confirmatory (panel) | Development corpus | Relation |
  |---|---|---|
  | `Fetal_cardiotocography_dataset` openml-46863 (class.) | `cardiotocography` openml-1466 | 2126 rows, **identical 10-class proportions**; 37 vs 36 features, so the D-C2 content rule (requires equal feature count) missed it |
  | `communities_and_crime` openml-46286 (regr.) | `us_crime` openml-42730 (regr.) | 1994 rows, **identical target quantiles** [0.03,0.07,0.15,0.33,0.59]; 123 vs 127 features |
  | `crimecommunitynums2` 41969 (regr.), `communities-and-crime-binary` 43891 (class.) | `us_crime` | same 1994 records, other target / binarized |
  | `electrical_grid_stability_simulated_classification` 46298 (class.) | `grid_stability` openml-44973 (regr.) | same 10000×13 data, classification version of the target |
  | `cholesterol` openml-204 (regr.) | `heart_disease_cleveland` (pmlb) | same 303×14 Cleveland records, other target |
  | `heart-statlog` openml-53 (class.) | `heart_disease_cleveland` | Statlog heart = 270-record subset of Cleveland |
  | `thyroid-allbp` openml-40474 (class.) | `sick` openml-38; `allbp` listed as excluded | same Garavan thyroid patients; **D-C2 itself names `thyroid-allbp` as a renamed re-upload of the original corpus**, yet it is ACCEPTED in the final run (`select_classification.log` line 36) |
  | `TabClustPFN-openml-16` openml-48185 (class.) | `mfeat-karhunen` listed as duplicate of `mfeat-factors` (in corpus) | re-upload of openml-16; `base_name` strips `TabClustPFN-uci-` but not `TabClustPFN-openml-` |
  | `TabClustPFN-uci-breast` 48190 (class.) | `breast_cancer` (pmlb, 286 rows, [0.3,0.7]) | 277 rows (= 286 minus missing), [0.29,0.71] |
  | `glass` openml-1005 (class.) | `glass2` (pmlb, 163 rows) | glass2 is a subset of glass |

  In addition the "180" are not 180 independent datasets: five names occur in both panels (`bank8FM`, `servo`,
  `triazines`, `Fetal_cardiotocography_dataset`, `melbourne_airbnb`); within regression, `S1`/`S3` (synthetic
  cluster benchmarks) and the two crime datasets are each other's "nearest" transfer source; `ELE-1`/`ELE-2`
  both accepted despite the one-per-family rule; three `TabClustPFN-*` datasets accepted while two others
  were rejected as the same family.
* **Impact.** Re-running the frozen tests without the 12 suspects does not change conclusions (my
  re-analysis of `analysis_confirm.json`): H3′ 60/68 = 0.882, $p=2.9\times10^{-7}$; H5a 51/57 = 0.895,
  $p=8.7\times10^{-7}$; H5b 53/64 = 0.828, $p=7.7\times10^{-5}$. So conclusions survive, but the
  disjointness claim does not, and D-C2's stated purpose was not achieved.
* **Fix.** Report the overlap, give the sensitivity analysis as a pre-declared deviation D-C5, replace
  "disjoint/new" by an accurate statement, and use a record-level (not feature-count-gated) duplicate test.
  Preregistration rests only on author-controlled git timestamps (whole project 16–18 Dec 2026); an external
  time-stamped registry would strengthen it (subject to the author's authorization).

### M3. H2 ("no heterogeneous flip certified, 0/720") has no power and a misleading interval
* **Where.** Abstract; Sec. 9.2 Results ("exact 95 % interval $[0,0.0051]$").
* **Why.** (a) A flip requires $\mathrm{UCB}(h(r))\le\alpha<L(\eta)$ with $L=\max\hat H-r_B$, $r_B$ a
  Bernstein radius with a union over $2^{11}$ vertices and an *a priori* range $\beta^d$. With $n=3000$,
  $R=10$: $r_B=0.105,0.132,0.189,0.299,0.507$ at $r=0.5$, $\eta=0.05..0.25$, and $0.355, 6.0, 69, 509, 2774$
  at $r=0.9$. A certified flip at $r=0.5$, $\eta=0.10$ needs the box supremum to exceed the scalar UCB by
  about $0.13$; at $r=0.9$ it is impossible for $\eta\ge0.10$. Among the 543 scalar-safe combinations the
  maximum of $L(\eta)$ over all $\eta$ is **exactly 0.0**. (b) The denominator 720 includes 177 combinations
  that are not scalar-safe and cannot flip by definition. (c) The 720 are 4 dependent cells per dataset
  (two arms, two centres) and two panels; at most 180 (really fewer, M2) independent units. Clopper–Pearson
  upper limits: 0/720 → 0.0051; 0/543 → 0.0068; 0/180 → 0.020; 0/90 → 0.040. The preregistration itself
  says the pilot had "sin potencia" for H2 (`protocols/HYPOTHESES.md`).
* **Fix.** Report H2 with the minimum detectable gap, restrict the denominator to scalar-safe units,
  cluster by dataset, and drop it from the abstract or state "the design could not have detected flips
  smaller than ≈0.13 in harm".

### M4. The headline robustness is almost entirely determined by the scalar margin; comparators are vacuous by construction
* **Where.** Abstract ("84–89 % certified robust"); Sec. 9.2; Table 5 ("Global cert." and Lipschitz
  "certified nothing").
* **Evidence.** Among scalar-safe datasets (centre 0.5), "robust at $\eta=0.10$" coincides with
  "$\mathrm{UCB}(h(\frac12))\le 0.07$" in 98.6 % (class./transfer), 100 % (class./ICM), 97.0 % (regr./transfer)
  of cases; non-robust ones all have UCB in $[0.065,0.099]$. About half of the robust datasets have
  $\hat h(\frac12)\le0.01$ (33/66, 30/54, 30/56). The Lipschitz comparator $\mathrm{UCB}+q\eta$ with $q=11$
  exceeds $\alpha=0.10$ for every $\eta\ge0.01$, so it **cannot** certify anything on the grid; the global
  certificate's radius $\sqrt{2v^d\log(K/\gamma)/n}$ with $v=20/11$, $d=11$, $n=3000$ exceeds 1 (median
  reported value 1.0 in `descriptive_confirm.json`), and truncated depths pay $\P_m(M>d)$ with median $M\approx6$–$8$.
  $p_0=0.6$ was chosen because $p_0=0.7$ gave power 0.30–0.72 (`STATISTICAL_ANALYSIS_PLAN.md`), with a pilot
  proportion of 0.83–0.90, so H3′/H5a/H5b were close to guaranteed.
* **Fix.** State that the certificate certifies robustness essentially when the scalar margin is ≥ ~0.03;
  add a non-vacuous comparator (e.g. the non-adaptive box certificate, a first-order bound with
  IS-estimated partial derivatives $\partial_t H(r)$, or Monte Carlo at random heterogeneous $\boldsymbol\rho$);
  remove the "certified nothing" comparisons from the evidence or label them as structurally vacuous.

### M5. The empirical study does not use the overlap theory, and the reported declines are certificate floors
* **Where.** Sec. 6 ("as observed in Section 9"), Sec. 9 descriptives ("At centre 0.9 robustness at 0.10
  dropped ... as predicted by the larger $\kappa$"), Discussion ("effective overlap principle").
* **Evidence.** `experiments/confirm/analyse_confirm.py` calls `box_certificate(...)` without `max_overlap`,
  so $d=q=11$ (`src/heterobo/certificates.py`, `d = rec.q if max_overlap is None`). With $\hat H\equiv0$ and
  $\overline{DW^2}\equiv0$ (harm identically zero) the variance-adaptive upper bound is already
  0.017, 0.024, 0.041, 0.078, **0.151** at $r=0.5$, $\eta=0.05..0.25$ and 0.024, **0.100**, 0.179, 0.372, 0.839 at
  $r=0.9$. Hence "0 robust at $\eta=0.25$" (all cells; the column is omitted from Table 5) and "0 robust at
  $\eta\ge0.15$, $r=0.9$" are guaranteed regardless of the data, and $r=0.9,\eta=0.10$ sits exactly at the
  floor. H4 (radius explained by overlap) failed and was withdrawn. So $d$ vs $q$ plays no role in any
  empirical result.
* **Fix.** Report the data-independent floor $U_{\min}(\eta,r)$ next to each column; describe the drop as a
  power limit of the certificate; state that the overlap-dependent results have no empirical support here.

### M6. Proof gap in Thm 9 for the shared set actually used ("all reads but the last")
* **Where.** Thm 9 proof sketch ($\G_0=\sigma(U,\Tr_A)$) and Supp. S4.1 ("the event $\{\Tr_A=\tau\}$ is a
  cylinder on the coordinates of $S_A$").
* **Why.** With $S_A$ = all reads but the last (used in every empirical run: `overlap_pilot.py` line 55,
  `S_A = set(traj_a[C.PREFIX:C.BUDGET - 1])`), $\Tr_A$ contains $X_{j_{\rm last}}$, which is not on $S_A$.
  If $B$ visits $j_{\rm last}$ with $m_t=1$, then under the target $Y=X_{j_{\rm last}}$ is
  $\G_0$-measurable, its conditional law is $\delta$, not $P$, and the stated cancellation fails. The
  theorem remains true if $\G_0=\sigma(U,\Tr_A|_{S_A})$ and $C_A$ is $\G_0$-measurable (the stopping-set
  definition gives this), but the written proof is wrong for this case. The "last read" case is supported
  only by 1,280 enumeration checks; Lean covers only "shared set equal to all reads of A"
  (`OverlapTheorem.lean`, header and `overlap_change_of_measure`).
* **Fix.** Define $\G_0$ from the restricted trace, rewrite the proof, and extend the Lean model or state that
  the empirically used shared set is not formalized.

### M7. Lean claims stronger than the Lean statements
* Table 1 marks Thm 9 "end-to-end" without qualification and the abstract/Sec. 8 say "Theorem 9 end to end".
  Lean (`overlap_change_of_measure`) fixes the common information, covers only deterministic chronological
  masks, $\lambda\in(0,1)$, no rereads, and $S_A$ = all reads of $A$. Not covered: random $U$, spatial,
  predictable-adaptive and heterogeneous-coin masks (all asserted in Thm 9), general stopping sets, and the
  "last read" set used in the experiments (M6).
* Thm 12 "partial": `truncation_sandwich` is `a = L + e, 0 ≤ e ≤ x ⊢ L ≤ a ≤ L + x` (three lines of
  `linarith`); it has no probabilistic content.
* Thms 10 and 11 "yes": Lean proves the product bound on an abstract kernel process given a local-moment
  hypothesis (`second_moment_le`), single-step algebra (`minimax_lower`, `weighted_step` on the reduced
  $V_0=\pi^2/p+(1-\pi)^2/(1-p)$) and a recursion (`mix_moment_ge`). The link to the two-field model of
  `OverlapTheorem.lean` is not formalized. "Partial/core" is the accurate label.
* Thm 2 "core": only the harm curve, not the joint law (M1). `minimax_error` is $\max(p,1-p)\ge1/2$.
* What holds: 42 `#print axioms` lines; no `sorry`/`admit`/`axiom` (grep); all `.olean` files are newer than
  their sources (consistent with a successful build; I did not rebuild to avoid writing build artifacts).

### M8. Novelty is overstated for the reuse/statistical part (Sec. 5–6)
* **Guo et al. (1703.03453), Corollary 2**: when only some options change, "the worst case variance of PDIS
  is reduced from $\Omega(2^H)$ to $\Omega(2^K)$ where $K$ is ... the sum of the lengths of the [changed]
  options ... the reduced variance becomes independent of the horizon H". This is the "count only the $d$
  steps where target and proposal differ / depends on $d$, not $q$" principle; the paper cites Guo only for
  the exponential worst case.
* **Liu et al. (1910.06508), Lemma 4**: $\E_\mu[\rho^2\mid s]\le M_\rho^2\Rightarrow\E\rho_{0:k}^2\le M_\rho^{2k}$ by
  iterated conditioning — the same argument as Thm 10; extension from state to full history is immediate.
  **Metelli et al. (1809.06098), Prop. E.1**: $d_\alpha$ tensorization over the horizon.
* **Kallus (2205.10327), Thm 2**: sharp bounds obtained by applying Fréchet–Hoeffding at each level of the
  covariates — the structure of $\E_U\mathrm{Mk}^+(F_{A|U},F_{B|U})$ in Prop. 4. The "realizability" step is a
  one-paragraph block construction.
* **Kuzborskij et al. (2006.10460), Lemma 2** is the non-negative lower-tail inequality used for (1); the
  "fixed maximizer" step ($a_{m^\star}\le\hat a_{m^\star}+r\le\max_m\hat a_m+r$) is a one-line standard argument,
  not a new device.
* **Thm 13** is the statement that the $\chi^2$ divergence of a product perturbation of half-width $\eta$ is
  $\prod_t(1+\kappa\eta^2)-1$; the $d$-free radius is the scale at which this is $O(1)$. Known in the IS
  sample-size literature (e.g. Agapiou et al. 2017; Chatterjee & Diaconis 2018 — from general knowledge, not
  checked against full texts here). The claim is correct (and the scale $\eta\sim d^{-1/2}$ is the natural one
  at which heterogeneity can move $H$ by $O(1)$), but the exponential cost for any fixed $\eta$ remains
  $(1+\kappa\eta^2)^d$, and the precision term $b(\eta)=(1+2\eta)^d$ still grows with $d$.
* **Thm 11** is narrow: it bounds plain unnormalized per-revelation IS in one world where all slots are
  shared and $D$ is independent of everything; there, the trivial estimator $\bar D$ (or IS with the known
  control variate $\E_Q W=1$) has variance $a(1-a)/n$. "Matching lower bound" (Discussion) should be "lower
  bound for unnormalized per-revelation IS".
* **Fix.** Cite Guo Cor. 2, Liu Lemma 4 and Kallus Thm 2 at the points where the paper claims novelty;
  re-label Thm 10 and the certificate as "known technique, new setting"; narrow Thm 11's interpretation.

### M9. Mis-stated inequality in Thm 10
* **Where.** Thm 10: "$\E_Q[W_m^2]\le\prod v(X_{J_s})\le v_{\max}^d$".
* **Why.** The middle term is random (it depends on which revelations are shared along the realized path),
  so the inequality is ill-typed; read pointwise it is false: in the paper's own example (Supp. S4.3)
  $\E_Q[W^2_{1\cdot}]=9/4$ while $\prod v=3/2$ on paths with $M=1$ (prob. 2/9 under $Q$). The proof (the
  normalized martingale) gives only $\E_Q[W_m^2/\prod v]=1$, hence $\E_Q[W_m^2]\le v_{\max}^d$.
* **Fix.** State $\E_Q[W_m^2\,/\prod_{s:s_s=1}v(X_{J_s})]=1$ and $\E_Q[W_m^2]\le v_{\max}^d$.

---

## 4. Minor issues

1. Setting says $U$ is independent of $(X,Z)$, but in the implementation $U$ contains $X$ at the prefix
   (`eta[prefix] = xi[prefix]`). Harmless because nobody rereads prefix configurations, but say so.
2. Setting: "its trace determines its cost" while $C_A=\ind\{X_{1+U}\ge3\}$ depends on $U$, which is not in
   the trace $(J_1,X_1,J_2,X_2)$; write "determined by $(U,\Tr_A)$".
3. Coverage counts: with two box widths (`ETAS` in `coverage_study.py`) there are 16,800 local and 16,800
   two-sided certificates, not 8,400; the variance-adaptive count (25,200) uses the per-width convention.
   Coverage worlds have $q\in\{2,3\}$ only, far from the $q=11$ regime of the data.
4. Table 5 omits $\eta=0.25$ (all zeros, structural; see M5) although the text studies "boxes up to 0.25".
5. GP realizability: say that 88/120 worlds have constant $a_m$ (74 all zero, 3 all one); 6/32 non-trivial
   worlds have a gap.
6. "Each certificate has error at most $\gamma$ ... would hold even if 5 % were wrong": the number of wrong
   certificates is random; state a bound (e.g. Binomial tail) instead.
7. "Certified heterogeneous flip" is defined via a two-sided interval with coverage $1-2\gamma$ but the scalar
   UCB uses $\gamma$; state the joint error of the flip event.
8. Prop. 7 uses $r(u)=\P(B=1\mid u)$; the LP application to "the information class of Thm 2" assumes $r(u)$ is
   known per $u$, while the scalar evaluation gives only $\P(C_B=1)$. Clarify the information class.
9. "Variants without a random prefix exist" in the bullet list should carry the observation-model caveat of M1.
10. Selection inconsistency: `base_name` strips `tabclustpfn-uci-` but not `TabClustPFN-openml-`; the
    content rule requires identical feature counts, which one added/removed column defeats.
11. S1/S3 (openml 42110/42112) appear to be synthetic clustering benchmarks with the cluster label used as
    regression target; the ARTIFICIAL filter missed them.
12. Supplement: "Makarov plug-in" certified 7/157 and 28/157 (`results/pilot/marginal_bounds_p1.json`);
    only the DKW version is reported (0/157). Mention both.

---

## 5. Numbers checked

| Claim (location) | Paper | Evidence | Match |
|---|---|---|---|
| World 1 / World 2 $a_m$ (Table 2) | 1/12,1/24,1/8,1/12 / all 1/12 | `results/exact/counterexamples.json` C1; my `c1.py` | yes |
| Identical joint law of $(C_A,C_B)$ (Thm 2) | yes | my `c1.py` at 5 levels | yes (but not with $U$, M1) |
| Prefix-free $a$ and diluted $h$, $R_{\rm het}$ (Sec. 3) | 2/9,4/27,8/27; 4/45, 16/135 | C3; my `c3.py` | yes |
| Prop. 3 chrono vs spatial | 11/32 vs 5/16 | C5 | yes |
| Naive bound example | 9/4 > 25/12; 65/36 | C4 | yes |
| Stopping-set counterexample | 3/8 vs 1/2 | hand computation | yes |
| Hardness $a_m=\frac14+\mathrm{cut}/(16|E|)$, range $[9/32,5/16]$ | as stated | hand derivation; C8 | yes |
| $\kappa$, $\kappa=4(R-1)/(R+1)$, $1+\kappa/4=v_R$, $m_4$ | as stated | sympy | yes |
| Minimax factorization, lower-bound identity | as stated | sympy | yes |
| Crossing ratio max | 0.926 | `validation.json` 0.9259 | yes |
| Makarov vs Bernstein-stratum; LP better | 214/233; 12 | `identification.json` | yes |
| Makarov DKW on real data | 0/157 | `marginal_bounds_p1.json` | yes |
| GP worlds with gap; max gap | 6/120; 0.0154 (34/243 vs ≈0.1245) | `gp_realizability.json` | yes |
| Exact checks | 6,000 / 22,800 | `validation.json` V3/V4 6000, V5 22800 | yes |
| Coverage counts | 8,400 local, 8,400 two-sided | 42 rows×200×2 widths = 16,800 | no (undercount) |
| Pilot robust/safe | 25/30, 27/30 | `pilot36/phase6_analysis.json` | yes |
| Selection flow (Table 3) | 249/502 examined, 113/15, 31/6, 13/380, 2/11 | manifests `decisions` | yes |
| H3′, H5a, H5b | 66/74, 54/62, 56/67; p, p_Holm | `analysis_confirm.json`; recomputed with scipy | yes |
| Abstract 84–89 % | 0.836–0.892 | same | yes |
| H2 | 0/720, CI [0, 0.0051] | `analysis_confirm.json` | yes (but see M3) |
| Table 5 all 8 rows | as printed | `descriptive_confirm.json` | yes |
| $W$ sanity medians; max | 0.94–1.03; 0.05–0.22; 44 | same (0.941–1.028; 0.053–0.220; 44.29) | yes |
| E1 Table S? | 1/5 vs 65/69 etc.; Fisher p | `analysis_confirm.json` E1 | yes |
| H4 Spearman | +0.31 (p=0.007), −0.15, +0.17, +0.02 | `descriptive_confirm.json` | yes |
| Lean | 17 files, 42 theorems, standard axioms | `formal/HeteroBO`, `Axioms.lean` (42 lines), grep | yes (not rebuilt) |
| "180 new datasets, disjoint" | — | manifests vs upstream corpus | **no** (M2) |

---

## 6. Novelty assessment per contribution

| Contribution | Assessment | Basis |
|---|---|---|
| Lemma 1 (multiaffine, vertices, kernel dim $2^q-q-1$) | known | Rosenberg; Boros–Hammer; trivial linear algebra |
| Diagonal depends only on strata | known | Marichal et al. (1010.0162) Thm 4 context; Samaniego signatures |
| Thm 2 (non-identifiability, identical joint law) | partially new; significance limited | Kallus (2205.10327) Thm 1 for non-identification from marginals; new only as a construction, and depends on the cost-only observation model (M1) |
| Prop. 3 (chrono ≠ spatial) | new, small | enumeration example |
| Prop. 4 (Makarov sharp, realizable) | known / partially anticipated | Kallus Thm 2 (conditional Fréchet–Hoeffding, sharp); realizability is a trivial block construction |
| Prop. 5 (crossing, $\sqrt2$) | new but elementary; dominated by Prop. 4 | — |
| Props. 6–7, LP not sharp | new as far as I can see; small | not found in the provided texts |
| Thm 9 (change of measure) + stopping-set condition | known technique; condition is a careful routine observation | Rowland et al. (1910.07479) Prop. 4.2/CIS framework; Liu et al. (1910.06508) |
| Thm 10 ($v^d$, $\lambda=\frac12$ minimax) | partially anticipated | Liu Lemma 4; Metelli (1809.06098) Prop. E.1; Guo (1703.03453) Cor. 2 (only differing steps count); defensive mixture (Hesterberg, Owen–Zhou) |
| Thm 11 (IS lower bound, exact constant) | new as stated, narrow | Guo Thms 1–2 ($\Omega(2^H)$ for fixed behaviour); restricted to unnormalized per-revelation IS |
| Thm 12 (truncation) | known technique | optional stopping |
| Certificate (1), fixed maximizer | known | Maurer 2003; Kuzborskij Lemma 2; one-line max argument |
| Thm 13 (box, $\eta\asymp(\kappa d)^{-1/2}$) | partially anticipated | $\chi^2$/Rényi-2 tensorization (Metelli Prop. E.1); IS sample-size literature |
| Variance-adaptive certificate | new combination, valid | two-stage Maurer argument checked |
| Thm 14 (NP-hard with $d=2$) | known hardness, new realizable gadget | MAX-CUT/quadratic pseudo-Boolean optimization |
| Variable elimination | known | Dechter 1999 |
| Lean formalization | useful, scope overstated | M7 |
| Confirmatory study | new data, contaminated, low information | M2–M5 |

---

## 7. What survived the attacks

* All algebra I re-derived is correct: Thm 2 mask values and joint-law equality; prefix-free variants;
  crossing argument; swap identity; asymmetry bound (the independence of $\alpha(X)$ and $\beta(X)$ holds
  because they depend on disjoint coordinates of $X$ given no revisits); minimax factorization
  $2(p-\frac{1+\pi}2)(p-\pi^2)$; lower-bound identity $(1+\pi-2p)^2$; $\kappa$, $\kappa=4(R-1)/(R+1)$,
  $1+\kappa/4=v_R$; $m_4$; MAX-CUT gadget and range $[9/32,5/16]$; LP bound $11/72$.
* Thm 9 is correct for no-revisit policies with $\G_0$ built from the trace on $S_A$ (adaptivity of $J_t$
  under the target is handled by the sequential Radon–Nikodym argument); value-dependent shared sets are
  correctly excluded (3/8 vs 1/2 reproduced). In the BO instantiation, the cost uses true means of chosen
  configurations (`episodes.cost`), so dropping $A$'s last read is legitimate.
* Thm 12 (truncation) is correct: $\{M>d\}$ is decided before the $(d+1)$-st shared value is revealed.
* The variance-adaptive two-stage certificate is valid (intersection of the two events; the first stage
  bounds the second moment at the fixed population maximizer by the empirical maximum over vertices).
* Every number in the paper that I checked matches the JSON (one undercount, Minor 3).
* Confirmatory conclusions H3′/H5a/H5b survive removal of the contaminated datasets; Holm and the
  one-sided binomial tests (conditional on the random $N$) are correctly computed; deviations D-C1..D-C4 are
  committed before the corresponding outcome files in git order (`87820aa` → `67618db` → `1442c55` →
  `8ff45a2`/`5f814f2` → `d9eb71e` selection → `1959b47` tables → `f710b25` records → `66ca679` D-C4 →
  `1f5267b` analysis), and none changed a test, threshold or estimator.
* Lean: 42 theorems with only standard axioms, no `sorry`; build artifacts are consistent with the sources.
