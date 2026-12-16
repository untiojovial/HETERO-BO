---
title: "HETERO-BO — Priority literature review (Phase 0)"
date: "2026-12-16"
---

**Scope and limitations.** Targeted search with the environment's web search tool; bibliographic records and
abstracts were verified, **not full texts** (except the author's own manuscript). See `priority_audit.md`.

## 1. Multiaffine structure and the diagonal

That a polynomial linear in each variable attains its extrema at cube vertices is classical (Rosenberg 1972;
Boros and Hammer 2002). The diagonal keeps only Hamming-weight averages. In system reliability, Marichal,
Mathonet and Waldhauser (2011) show that the signature representation holds for every coherent system iff the
component states are exchangeable, and Coolen and Coolen-Maturi (2012) introduce the survival signature for
several component types: the closest algebraic precedent of our diagonal information loss.

## 2. Partial identification of harm

The harmed fraction is not identified by the marginals (Makarov-type sharp bounds; Fan and Park 2010, with
later corrections noted by citing work; Kallus 2022). We show that even the full scalar family of couplings
does not identify heterogeneous safety. Our crossing bound is dominated by Makarov when the marginals are
known; we did not find it published.

## 3. Common random numbers in BO

Pearce, Poloczek and Branke (2022) model seeds in the GP for variance reduction of means; our target is a
threshold harm whose definition changes with the coupling.

## 4. Importance sampling

Defensive mixtures (Hesterberg 1995; Owen and Zhou 2000) bound weights; our $\lambda=1/2$ proposal is a
defensive mixture and its two-target minimax optimality is elementary. Conditional IS (Rowland et al. 2020;
Liu, Bacon and Brunskill 2020) removes irrelevant factors; overlap reduction is a structural instance. Wang,
Agarwal and Dudík (2017) give minimax lower bounds for off-policy evaluation, a starting point for a lower
bound in $d$. Maurer's (2003) inequality yields the range-free upper certificate.

## 5. Robustness, transport, control

Non-rectangular robust MDPs (Goyal and Grand-Clément 2023) and bicausal optimal transport (Moulos 2020) frame
history-dependent masks (future work).

## 6. Boolean functions

Noise sensitivity and revealment (Schramm and Steif 2010; O'Donnell, Saks, Schramm and Servedio 2005) for the
sensitivity route, not yet developed.

## 7. Safe BO

SafeOpt (Sui et al. 2015) and DRBO (Kirschner et al. 2020) are comparators if the optimizer is developed.

## 8. Conclusion

A differentiable contribution exists as a theory of identification and complexity; anticipation risk is high
for the algebraic part (reliability) and for the IS identity. Details in `novelty_matrix.csv`.
