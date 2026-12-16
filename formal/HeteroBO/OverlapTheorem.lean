import HeteroBO.LazySampling

/-!
# Theorem 5, end to end: the overlap change of measure in the field model

* Catalogue `ι`, values `V`, laws `P j`.  The full random field is `w : ι ⊕ ι → V`: `w (inl j) = X_j`
  (reference) and `w (inr j) = Z_j` (fresh), all independent with laws `P j`.
* Records are the revealed values only (`Unit × V`, newest first).  Which configuration each value belongs to,
  and whether it was revealed to `A` or to `B`, is reconstructed by replaying the policies (`state`).
* `A` (policy `nextA`) reads reference values first; then `B` (policy `nextB`) reveals, at its `t`-th read of a
  configuration `J`: if `m t` (keep) the reference value (`X_J`, already known when `A` read `J`), otherwise the
  fresh value `Z_J`.  Policies never re-read a configuration.
* `lazy_sampling` turns the field model into the kernel process `K m` (proved, not assumed); the proposal `Q`
  mixes `δ_{X_J}` and `P_J` with weight `λ` at shared reads; `change_of_measure_c` then gives
  `a_m = E_Q[D · W_m]` with `W_m` the product of the local ratios `K m / Q`.
-/

open Finset BigOperators

namespace HeteroBO

variable {ι V : Type*} [Fintype ι] [DecidableEq ι] [Fintype V] [DecidableEq V] [Inhabited V]

/-- Value previously revealed for configuration `J` (if any). -/
def lookupV (J : ι) (a : List (ι × V)) : V := ((a.find? (fun p => p.1 = J)).map Prod.snd).getD default

section model
variable (nextA nextB : List (ι × V) → Option ι)

/-- Replay: histories of `A` and `B` (configuration, value), newest first. -/
def state : List (Unit × V) → List (ι × V) × List (ι × V)
  | [] => ([], [])
  | r :: h =>
      let s := state h
      match nextA s.1 with
      | some j => ((j, r.2) :: s.1, s.2)
      | none =>
        match nextB s.2 with
        | some J => (s.1, (J, r.2) :: s.2)
        | none => s

/-- The field-model procedure for mask `m` (slot index = number of `B` reads so far). -/
def actM (m : ℕ → Bool) (h : List (Unit × V)) : Act (ι ⊕ ι) Unit V :=
  let s := state nextA nextB h
  match nextA s.1 with
  | some j => Act.read (Sum.inl j) ()
  | none =>
    match nextB s.2 with
    | none => Act.stop
    | some J =>
      if m s.2.length then
        (if J ∈ s.1.map Prod.fst then Act.emit () (lookupV J s.1) else Act.read (Sum.inl J) ())
      else Act.read (Sum.inr J) ()

lemma state_cons_A (r : Unit × V) (h : List (Unit × V)) (j : ι) (hj : nextA (state nextA nextB h).1 = some j) :
    state nextA nextB (r :: h) = ((j, r.2) :: (state nextA nextB h).1, (state nextA nextB h).2) := by
  simp [state, hj]

lemma state_cons_B (r : Unit × V) (h : List (Unit × V)) (J : ι) (hn : nextA (state nextA nextB h).1 = none)
    (hJ : nextB (state nextA nextB h).2 = some J) :
    state nextA nextB (r :: h) = ((state nextA nextB h).1, (J, r.2) :: (state nextA nextB h).2) := by
  simp [state, hn, hJ]

lemma state_cons_stop (r : Unit × V) (h : List (Unit × V)) (hn : nextA (state nextA nextB h).1 = none)
    (hn' : nextB (state nextA nextB h).2 = none) : state nextA nextB (r :: h) = state nextA nextB h := by
  simp [state, hn, hn']

lemma actM_A (m : ℕ → Bool) (h : List (Unit × V)) (j : ι) (hj : nextA (state nextA nextB h).1 = some j) :
    actM nextA nextB m h = Act.read (Sum.inl j) () := by
  simp [actM, hj]

lemma actM_stop (m : ℕ → Bool) (h : List (Unit × V)) (hn : nextA (state nextA nextB h).1 = none)
    (hn' : nextB (state nextA nextB h).2 = none) : actM nextA nextB m h = Act.stop := by
  simp [actM, hn, hn']

lemma actM_B (m : ℕ → Bool) (h : List (Unit × V)) (J : ι) (hn : nextA (state nextA nextB h).1 = none)
    (hJ : nextB (state nextA nextB h).2 = some J) :
    actM nextA nextB m h =
      if m (state nextA nextB h).2.length then
        (if J ∈ (state nextA nextB h).1.map Prod.fst then Act.emit () (lookupV J (state nextA nextB h).1)
         else Act.read (Sum.inl J) ())
      else Act.read (Sum.inr J) () := by
  simp [actM, hn, hJ]

lemma state_B_empty (h : List (Unit × V)) (j : ι) (hj : nextA (state nextA nextB h).1 = some j) :
    (state nextA nextB h).2 = [] := by
  induction h generalizing j with
  | nil => rfl
  | cons r h ih =>
    rcases hA' : nextA (state nextA nextB h).1 with _ | j'
    · rcases hB' : nextB (state nextA nextB h).2 with _ | J
      · rw [state_cons_stop nextA nextB r h hA' hB'] at hj ⊢; rw [hA'] at hj; exact absurd hj (by simp)
      · rw [state_cons_B nextA nextB r h J hA' hB'] at hj; rw [hA'] at hj; exact absurd hj (by simp)
    · rw [state_cons_A nextA nextB r h j' hA']; exact ih j' hA'

/-- Coordinates read so far are those of `A`'s configurations (reference copy) and of `B`'s configurations. -/
lemma readSet_sub (m : ℕ → Bool) (h : List (Unit × V)) :
    ∀ x ∈ readSet (actM nextA nextB m) h,
      (∃ j ∈ (state nextA nextB h).1.map Prod.fst, x = Sum.inl j) ∨
      (∃ J ∈ (state nextA nextB h).2.map Prod.fst, x = Sum.inl J ∨ x = Sum.inr J) := by
  induction h with
  | nil => intro x hx; simp [readSet] at hx
  | cons r h ih =>
    intro x hx
    rcases hA' : nextA (state nextA nextB h).1 with _ | j
    · rcases hB' : nextB (state nextA nextB h).2 with _ | J
      · -- stopped: nothing new is read
        have hact := actM_stop nextA nextB m h hA' hB'
        simp only [readSet, hact] at hx
        rw [state_cons_stop nextA nextB r h hA' hB']
        exact ih x hx
      · have hst := state_cons_B nextA nextB r h J hA' hB'
        have hact := actM_B nextA nextB m h J hA' hB'
        have hprev : ∀ y ∈ readSet (actM nextA nextB m) h,
            (∃ j ∈ (state nextA nextB (r :: h)).1.map Prod.fst, y = Sum.inl j) ∨
            (∃ J' ∈ (state nextA nextB (r :: h)).2.map Prod.fst, y = Sum.inl J' ∨ y = Sum.inr J') := by
          intro y hy
          rw [hst]
          rcases ih y hy with h1 | ⟨J', hJ', h2⟩
          · exact Or.inl h1
          · exact Or.inr ⟨J', by simp [hJ'], h2⟩
        simp only [readSet] at hx
        split at hx
        · next k l hk =>
          rcases Finset.mem_insert.mp hx with rfl | hx'
          · right; refine ⟨J, by rw [hst]; simp, ?_⟩
            rw [hact] at hk
            split_ifs at hk
            · simp only [Act.read.injEq] at hk; exact Or.inl hk.1.symm
            · simp only [Act.read.injEq] at hk; exact Or.inr hk.1.symm
          · exact hprev x hx'
        · exact hprev x hx
    · have hst := state_cons_A nextA nextB r h j hA'
      have hact := actM_A nextA nextB m h j hA'
      simp only [readSet, hact] at hx
      rw [hst]
      rcases Finset.mem_insert.mp hx with rfl | hx'
      · left; exact ⟨j, by simp, rfl⟩
      · rcases ih x hx' with ⟨j', hj', e⟩ | ⟨J', hJ', e⟩
        · left; exact ⟨j', by simp [hj'], e⟩
        · rw [state_B_empty nextA nextB h j hA'] at hJ'; simp at hJ'

/-- Freshness of the field-model procedure (needed by `lazy_sampling`). -/
lemma actM_fresh (hA : ∀ a j, nextA a = some j → j ∉ a.map Prod.fst)
    (hB : ∀ b J, nextB b = some J → J ∉ b.map Prod.fst) (m : ℕ → Bool) :
    ∀ h k l, actM nextA nextB m h = Act.read k l → k ∉ readSet (actM nextA nextB m) h := by
  intro h k l hact hk
  have hsub := readSet_sub nextA nextB m h k hk
  rcases hA' : nextA (state nextA nextB h).1 with _ | j
  · rcases hB' : nextB (state nextA nextB h).2 with _ | J
    · rw [actM_stop nextA nextB m h hA' hB'] at hact; exact absurd hact (by simp)
    · rw [actM_B nextA nextB m h J hA' hB'] at hact
      have hfB := hB _ _ hB'
      by_cases hm : m (state nextA nextB h).2.length
      · by_cases hmem : J ∈ (state nextA nextB h).1.map Prod.fst
        · rw [if_pos hm, if_pos hmem] at hact; exact absurd hact (by simp)
        · rw [if_pos hm, if_neg hmem] at hact
          injection hact with e1 e2
          subst e1
          rcases hsub with ⟨j', hj', e⟩ | ⟨J', hJ', e⟩
          · injection e with e; subst e; exact hmem hj'
          · rcases e with e | e
            · injection e with e; subst e; exact hfB hJ'
            · exact absurd e (by simp)
      · rw [if_neg hm] at hact
        injection hact with e1 e2
        subst e1
        rcases hsub with ⟨j', hj', e⟩ | ⟨J', hJ', e⟩
        · exact absurd e (by simp)
        · rcases e with e | e
          · exact absurd e (by simp)
          · injection e with e; subst e; exact hfB hJ'
  · rw [actM_A nextA nextB m h j hA'] at hact
    simp only [Act.read.injEq] at hact
    rw [← hact.1] at hsub
    rcases hsub with ⟨j', hj', e⟩ | ⟨J', hJ', _⟩
    · simp only [Sum.inl.injEq] at e; rw [e] at hA'; exact hA _ _ hA' hj'
    · rw [state_B_empty nextA nextB h j hA'] at hJ'; simp at hJ'

end model

/-! ### Change of measure for record processes driven by `act` -/

section com
variable {κ L Ω : Type*} [Fintype L] [Fintype Ω]

noncomputable def EQWc (act : List (L × Ω) → Act κ L Ω) (P Q : List (L × Ω) → L × Ω → ℝ) :
    ℕ → List (L × Ω) → ℝ → (List (L × Ω) → ℝ) → ℝ
  | 0, h, acc, f => acc * f h
  | T + 1, h, acc, f =>
      match act h with
      | Act.stop => acc * f h
      | _ => ∑ r, Q h r * EQWc act P Q T (r :: h) (acc * (P h r / Q h r)) f

theorem change_of_measure_c (act : List (L × Ω) → Act κ L Ω) (P Q : List (L × Ω) → L × Ω → ℝ)
    (hac : ∀ h r, Q h r = 0 → P h r = 0) (T : ℕ) :
    ∀ h acc f, EQWc act P Q T h acc f = acc * EPc act P T h f := by
  induction T with
  | zero => intro h acc f; rfl
  | succ T ih =>
    intro h acc f
    have step : ∑ r, Q h r * EQWc act P Q T (r :: h) (acc * (P h r / Q h r)) f =
        acc * ∑ r, P h r * EPc act P T (r :: h) f := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro r _
      rw [ih]
      by_cases hq : Q h r = 0
      · rw [hq, hac h r hq]; ring
      · field_simp; ring
    rcases hact : act h with _ | ⟨k, l⟩ | ⟨l, v⟩
    · simp [EQWc, EPc, hact]
    · simp only [EQWc, EPc, hact]; exact step
    · simp only [EQWc, EPc, hact]; exact step
end com

/-! ### Theorem 5 -/

section thm
variable (nextA nextB : List (ι × V) → Option ι) (P : ι → V → ℝ) (lam : ℝ)

/-- Field laws: both copies of each configuration have law `P j`. -/
def fieldLaw (P : ι → V → ℝ) : ι ⊕ ι → V → ℝ
  | Sum.inl j => P j
  | Sum.inr j => P j

/-- The overlap proposal `Q`: like the target, except that at a `B` read of a configuration already read by
`A` it reveals `λ δ_{X_J} + (1-λ) P_J`. -/
noncomputable def proposal (h : List (Unit × V)) (r : Unit × V) : ℝ :=
  let s := state nextA nextB h
  match nextA s.1 with
  | some j => P j r.2
  | none =>
    match nextB s.2 with
    | none => 0
    | some J =>
      if J ∈ s.1.map Prod.fst then
        lam * (if r.2 = lookupV J s.1 then 1 else 0) + (1 - lam) * P J r.2
      else P J r.2

lemma proposal_ac (hP : ∀ j v, 0 ≤ P j v) (hl0 : 0 < lam) (hl1 : lam < 1) (m : ℕ → Bool) :
    ∀ h r, proposal nextA nextB P lam h r = 0 →
      lazyKernel (actM nextA nextB m) (fieldLaw P) h r = 0 := by
  intro h r hq
  rcases hA' : nextA (state nextA nextB h).1 with _ | j
  · rcases hB' : nextB (state nextA nextB h).2 with _ | J
    · simp [lazyKernel, actM_stop nextA nextB m h hA' hB']
    · simp only [proposal, hA', hB'] at hq
      rw [lazyKernel, actM_B nextA nextB m h J hA' hB']
      have h1 : 0 ≤ lam * (if r.2 = lookupV J (state nextA nextB h).1 then (1:ℝ) else 0) := by
        apply mul_nonneg hl0.le; split_ifs <;> norm_num
      have h2 : 0 ≤ (1 - lam) * P J r.2 := mul_nonneg (by linarith) (hP J r.2)
      by_cases hmem : J ∈ (state nextA nextB h).1.map Prod.fst
      · rw [if_pos hmem] at hq
        have hq1 : lam * (if r.2 = lookupV J (state nextA nextB h).1 then (1:ℝ) else 0) = 0 := by linarith
        have hq2 : (1 - lam) * P J r.2 = 0 := by linarith
        have hPJ : P J r.2 = 0 := by
          rcases mul_eq_zero.mp hq2 with h | h
          · linarith
          · exact h
        have hne : r.2 ≠ lookupV J (state nextA nextB h).1 := by
          intro e; rw [if_pos e, mul_one] at hq1; linarith
        by_cases hm : m (state nextA nextB h).2.length
        · simp only [hm, if_true, hmem]
          split_ifs with he
          · exact absurd (by rw [he]) hne
          · rfl
        · simp [hm, fieldLaw, hPJ]
      · rw [if_neg hmem] at hq
        by_cases hm : m (state nextA nextB h).2.length
        · simp [hm, hmem, fieldLaw, hq]
        · simp [hm, fieldLaw, hq]
  · simp only [proposal, hA'] at hq
    simp [lazyKernel, actM_A nextA nextB m h j hA', fieldLaw, hq]

/-- **Theorem 5 (formal).**  For every chronological mask `m` and every function `D` of the revealed values
(the harm indicator is one), the expectation in the field model equals the proposal expectation of
`D · W_m`, where `W_m` multiplies the local ratios `K_m / Q` (equal to 1 except at `B`'s reads of
configurations already read by `A`). -/
theorem overlap_change_of_measure (hA : ∀ a j, nextA a = some j → j ∉ a.map Prod.fst)
    (hB : ∀ b J, nextB b = some J → J ∉ b.map Prod.fst)
    (hP : ∀ j v, 0 ≤ P j v) (hsum : ∀ j, ∑ v, P j v = 1) (hl0 : 0 < lam) (hl1 : lam < 1)
    (m : ℕ → Bool) (T : ℕ) (D : List (Unit × V) → ℝ) :
    ∑ w : ι ⊕ ι → V, (∏ k, fieldLaw P k (w k)) * D (run (actM nextA nextB m) w T []) =
      EQWc (actM nextA nextB m) (lazyKernel (actM nextA nextB m) (fieldLaw P))
        (proposal nextA nextB P lam) T [] 1 D := by
  have hs : ∀ k, ∑ v, fieldLaw P k v = 1 := by
    intro k; cases k <;> simp [fieldLaw, hsum]
  rw [lazy_sampling (actM nextA nextB m) (fieldLaw P) hs (actM_fresh nextA nextB hA hB m) T D,
    change_of_measure_c _ _ _ (proposal_ac nextA nextB P lam hP hl0 hl1 m), one_mul]

/-! ### The model is faithful and the weights are the local ratios of the paper -/

/-- `A`'s records carry the reference values of the field. -/
def InvA (w : ι ⊕ ι → V) (h : List (Unit × V)) : Prop :=
  ∀ p ∈ (state nextA nextB h).1, p.2 = w (Sum.inl p.1)

lemma lookupV_eq (a : List (ι × V)) (J : ι) (w : ι ⊕ ι → V) (hinv : ∀ p ∈ a, p.2 = w (Sum.inl p.1))
    (hmem : J ∈ a.map Prod.fst) : lookupV J a = w (Sum.inl J) := by
  unfold lookupV
  rcases hf : a.find? (fun p => p.1 = J) with _ | p
  · exfalso
    rw [List.find?_eq_none] at hf
    obtain ⟨p, hp, rfl⟩ := List.mem_map.mp hmem
    exact hf p hp (by simp)
  · have hp := List.mem_of_find?_eq_some hf
    have hpJ := List.find?_some hf
    simp only [decide_eq_true_eq] at hpJ
    rw [hf]
    show p.2 = w (Sum.inl J)
    rw [← hpJ, ← hinv p hp]

/-- Along every execution, `A`'s records are the reference values `X_j = w (inl j)`. -/
lemma run_invA (m : ℕ → Bool) (w : ι ⊕ ι → V) (T : ℕ) :
    ∀ h, InvA nextA nextB w h → InvA nextA nextB w (run (actM nextA nextB m) w T h) := by
  induction T with
  | zero => intro h hh; exact hh
  | succ T ih =>
    intro h hh
    rcases hA' : nextA (state nextA nextB h).1 with _ | j
    · rcases hB' : nextB (state nextA nextB h).2 with _ | J
      · simp only [run, actM_stop nextA nextB m h hA' hB']; exact hh
      · have hst : ∀ r, (state nextA nextB (r :: h)).1 = (state nextA nextB h).1 := by
          intro r; rw [state_cons_B nextA nextB r h J hA' hB']
        have hinv : ∀ r, InvA nextA nextB w (r :: h) := by
          intro r p hp; rw [hst] at hp; exact hh p hp
        simp only [run, actM_B nextA nextB m h J hA' hB']
        split_ifs <;> exact ih _ (hinv _)
    · simp only [run, actM_A nextA nextB m h j hA']
      apply ih
      intro p hp
      rw [state_cons_A nextA nextB _ h j hA'] at hp
      rcases List.mem_cons.mp hp with rfl | hp'
      · rfl
      · exact hh p hp'

/-- A kept revelation of a configuration already read by `A` reveals the reference value `X_J`. -/
lemma emit_is_reference (m : ℕ → Bool) (w : ι ⊕ ι → V) (h : List (Unit × V)) (hh : InvA nextA nextB w h)
    (l : Unit) (v : V) (he : actM nextA nextB m h = Act.emit l v) :
    ∃ J, nextB (state nextA nextB h).2 = some J ∧ v = w (Sum.inl J) := by
  rcases hA' : nextA (state nextA nextB h).1 with _ | j
  · rcases hB' : nextB (state nextA nextB h).2 with _ | J
    · rw [actM_stop nextA nextB m h hA' hB'] at he; exact absurd he (by simp)
    · rw [actM_B nextA nextB m h J hA' hB'] at he
      split_ifs at he with hm hmem
      · injection he with _ e2
        exact ⟨J, rfl, by rw [← e2]; exact lookupV_eq _ J w hh hmem⟩
      all_goals exact absurd he (by simp)
  · rw [actM_A nextA nextB m h j hA'] at he; exact absurd he (by simp)

/-- Off the shared `B` reads, target and proposal kernels coincide (local ratio 1). -/
lemma kernel_eq_off_shared (m : ℕ → Bool) (h : List (Unit × V)) (r : Unit × V)
    (hns : ¬ ∃ J, nextA (state nextA nextB h).1 = none ∧ nextB (state nextA nextB h).2 = some J ∧
      J ∈ (state nextA nextB h).1.map Prod.fst) :
    lazyKernel (actM nextA nextB m) (fieldLaw P) h r = proposal nextA nextB P lam h r := by
  rcases hA' : nextA (state nextA nextB h).1 with _ | j
  · rcases hB' : nextB (state nextA nextB h).2 with _ | J
    · simp [lazyKernel, actM_stop nextA nextB m h hA' hB', proposal, hA', hB']
    · have hmem : J ∉ (state nextA nextB h).1.map Prod.fst := fun hm => hns ⟨J, hA', hB', hm⟩
      rw [lazyKernel, actM_B nextA nextB m h J hA' hB']
      simp only [proposal, hA', hB', if_neg hmem]
      split_ifs <;> simp [fieldLaw]
  · simp [lazyKernel, actM_A nextA nextB m h j hA', proposal, hA', fieldLaw]

/-- At a shared `B` read (reference value `c`): keep target `1{v = c}`, refresh target `P_J(v)`, proposal
`λ 1{v = c} + (1 - λ) P_J(v)`; their ratios are the weights `w(1; v)`, `w(0; v)` of Section 7.1. -/
lemma kernel_shared (m : ℕ → Bool) (h : List (Unit × V)) (r : Unit × V) (J : ι)
    (hA' : nextA (state nextA nextB h).1 = none) (hB' : nextB (state nextA nextB h).2 = some J)
    (hmem : J ∈ (state nextA nextB h).1.map Prod.fst) :
    lazyKernel (actM nextA nextB m) (fieldLaw P) h r =
        (if m (state nextA nextB h).2.length then
          (if r.2 = lookupV J (state nextA nextB h).1 then 1 else 0) else P J r.2) ∧
    proposal nextA nextB P lam h r =
        lam * (if r.2 = lookupV J (state nextA nextB h).1 then 1 else 0) + (1 - lam) * P J r.2 := by
  constructor
  · rw [lazyKernel, actM_B nextA nextB m h J hA' hB']
    by_cases hm : m (state nextA nextB h).2.length
    · simp only [hm, if_true, if_pos hmem]
      by_cases he : r.2 = lookupV J (state nextA nextB h).1
      · rw [if_pos he, if_pos (show r = ((), lookupV J (state nextA nextB h).1) by
          rcases r with ⟨u, v⟩; cases u; simp only at he; rw [he])]
      · rw [if_neg he, if_neg (show r ≠ ((), lookupV J (state nextA nextB h).1) by
          intro e; apply he; rw [e])]
    · simp [hm, fieldLaw]
  · simp [proposal, hA', hB', hmem]

end thm

end HeteroBO
