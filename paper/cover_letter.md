# DRAFT cover letter — NOT SENT

*Draft prepared for the author. Nothing has been submitted. Items in brackets must be completed or decided by the
author. Format follows the JMLR author instructions read on 2026-12-18 (https://www.jmlr.org/author-info.html):
the letter must contain (1) disclosure of overlapping publications, (2) co-author consent, (3) conflicts of
interest, (4) 3–5 suggested action editors, (5) 3–5 suggested reviewers, (6) keywords.*

---

Dear Editors,

Please consider the enclosed manuscript, "Beyond Scalar Couplings: Identifiability, Complexity and Local
Certification of Heterogeneous Harm Between Adaptive Optimizers", for publication in the Journal of Machine Learning
Research.

The paper asks what can be certified about the harm of one adaptive optimizer relative to another when the
randomness shared between their runs is heterogeneous. It shows (i) that the joint cost laws of
scalar experiments do not identify heterogeneous safety, even for realizable policies, while the same experiments with
logged traces do; (ii) sharp limits of marginal information and
genuine multi-mask constraints; (iii) the exact conditions under which one importance-sampling design serves every
sharing pattern (the identity and second-moment bound are known techniques, attributed in the paper), with an exact
lower bound for per-revelation proposals and a local certificate for boxes of radius of order $(\kappa d)^{-1/2}$; (iv) NP-hardness with
overlap two and a width-parameterized exact algorithm. Core steps are checked in Lean 4, with their scope stated. In a
preregistered study on 180 OpenML datasets, 84--89% of scalar-safe decisions were certified robust to moderate
heterogeneity, essentially when the scalar bound had some margin. The paper reports openly that part of the sample was
found, after the analysis, to overlap the development corpus (conclusions unchanged without it) and that the study had
no power to certify decision flips.

**1. Related submissions.** The paper builds on the author's manuscript "Is Transfer Safe? It Depends on the
Coupling: Certified Harm Curves for Comparing Adaptive Optimizers", currently under review at JMLR [manuscript
number to be added]. That manuscript studies the homogeneous (scalar) coupling. The present paper studies
heterogeneous couplings, proves theorems not contained there, and uses a separate confirmatory sample; it reuses the
policies, utility-table pipeline and development data of the earlier study only as a frozen experimental setting
and as exploratory pilot data. [Author: attach the earlier manuscript as a supplementary document if requested,
and decide whether to wait for its decision before submitting this one.]

**2. Consent.** [Single author / all co-authors are aware of and consent to this submission.]

**3. Conflicts of interest.** [To be completed.]

**4. Suggested action editors.** [3–5 names from the current JMLR action-editor list, without conflicts; to be
chosen by the author.]

**5. Suggested reviewers.** [3–5 names without conflicts; to be chosen by the author.]

**6. Keywords.** common random numbers; partial identification; importance sampling; certification; Bayesian
optimization; formal verification.

**Use of AI-assisted tools.** [Author to decide and state: the code, proofs, formalization and text were prepared
with the assistance of an AI system under the author's direction; the author has checked and takes full
responsibility for all content.]

Sincerely,
Eduardo Pérez González
[Affiliation, postal address, e-mail]
