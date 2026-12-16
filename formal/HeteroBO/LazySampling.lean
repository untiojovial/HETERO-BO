import HeteroBO.Basic

/-!
# Principle of deferred decisions for adaptive queries on a product space

A finite product space `w : κ → Ω` with independent coordinates of laws `μ k`.  A deterministic adaptive
procedure looks at its record list `h` (newest first) and either stops, reads a coordinate `k` it has never
read (recording `(l, w k)` with a label `l`), or emits a value `v` determined by the record (recording
`(l, v)`).  The law of the final record list equals the sequential kernel process

* `read k l`: next record `(l, v)` with probability `μ k v`;
* `emit l v`: next record `(l, v)` with probability 1.

`lazy_sampling`: `∑_w (∏_k μ k (w k)) f (run w T []) = EPc K T [] f`.
-/

open Finset BigOperators

namespace HeteroBO

inductive Act (κ L Ω : Type*) where
  | stop : Act κ L Ω
  | read : κ → L → Act κ L Ω
  | emit : L → Ω → Act κ L Ω

section
variable {κ L Ω : Type*} [Fintype κ] [DecidableEq κ] [Fintype L] [DecidableEq L] [Fintype Ω] [DecidableEq Ω]
variable (act : List (L × Ω) → Act κ L Ω)

/-- Execution on a complete field `w`. -/
def run (w : κ → Ω) : ℕ → List (L × Ω) → List (L × Ω)
  | 0, h => h
  | T + 1, h =>
      match act h with
      | Act.stop => h
      | Act.read k l => run w T ((l, w k) :: h)
      | Act.emit l v => run w T ((l, v) :: h)

/-- Sequential kernel of the lazy process. -/
noncomputable def lazyKernel (μ : κ → Ω → ℝ) (h : List (L × Ω)) (r : L × Ω) : ℝ :=
  match act h with
  | Act.stop => 0
  | Act.read k l => if r.1 = l then μ k r.2 else 0
  | Act.emit l v => if r = (l, v) then 1 else 0

/-- Expectation under a kernel process on records (newest first), stopping when `act` stops. -/
noncomputable def EPc (K : List (L × Ω) → L × Ω → ℝ) : ℕ → List (L × Ω) → (List (L × Ω) → ℝ) → ℝ
  | 0, h, f => f h
  | T + 1, h, f =>
      match act h with
      | Act.stop => f h
      | _ => ∑ r, K h r * EPc K T (r :: h) f

/-- Coordinates read along a record list. -/
def readSet : List (L × Ω) → Finset κ
  | [] => ∅
  | _ :: h =>
      match act h with
      | Act.read k _ => insert k (readSet h)
      | _ => readSet h

/-- Constraint weight of coordinate `j` imposed by the records `h`. -/
def cons : List (L × Ω) → κ → Ω → ℝ
  | [], _, _ => 1
  | r :: h, j, ω =>
      cons h j ω *
        match act h with
        | Act.read k _ => if k = j then (if ω = r.2 then 1 else 0) else 1
        | _ => 1
end

section
variable {κ L Ω : Type*} [Fintype κ] [DecidableEq κ] [Fintype L] [DecidableEq L] [Fintype Ω] [DecidableEq Ω]
variable (act : List (L × Ω) → Act κ L Ω)

lemma cons_fresh (h : List (L × Ω)) (k : κ) (hk : k ∉ readSet act h) (ω : Ω) : cons act h k ω = 1 := by
  induction h with
  | nil => rfl
  | cons r h ih =>
    simp only [cons]
    revert hk
    simp only [readSet]
    split
    · next k' l hact =>
      intro hk
      simp only [Finset.mem_insert, not_or] at hk
      rw [ih hk.2, if_neg (Ne.symm hk.1)]; simp
    · next hact =>
      intro hk
      simp [ih hk]
end

section
variable {κ L Ω : Type*} [Fintype κ] [DecidableEq κ] [Fintype L] [DecidableEq L] [Fintype Ω] [DecidableEq Ω]
variable (act : List (L × Ω) → Act κ L Ω) (μ : κ → Ω → ℝ)

/-- Mass of the cylinder set defined by the records. -/
noncomputable def mass (h : List (L × Ω)) : ℝ := ∏ j, ∑ ω, μ j ω * cons act h j ω

lemma sum_cylinder (h : List (L × Ω)) (c : ℝ) :
    ∑ w : κ → Ω, (∏ j, μ j (w j)) * (∏ j, cons act h j (w j)) * c = mass act μ h * c := by
  rw [← Finset.sum_mul]
  congr 1
  unfold mass
  rw [Fintype.prod_sum]
  apply Finset.sum_congr rfl
  intro w _
  rw [← Finset.prod_mul_distrib]

lemma cons_read (h : List (L × Ω)) (k : κ) (l : L) (hact : act h = Act.read k l) (v : Ω) (w : κ → Ω) :
    (∏ j, cons act ((l, v) :: h) j (w j)) = (∏ j, cons act h j (w j)) * (if w k = v then 1 else 0) := by
  simp only [cons, hact]
  rw [Finset.prod_mul_distrib]
  congr 1
  rw [Finset.prod_ite_eq]
  simp

lemma mass_read (hsum : ∀ k, ∑ ω, μ k ω = 1) (h : List (L × Ω)) (k : κ) (l : L)
    (hact : act h = Act.read k l) (hk : k ∉ readSet act h) (v : Ω) :
    mass act μ ((l, v) :: h) = μ k v * mass act μ h := by
  unfold mass
  rw [← Finset.mul_prod_erase _ _ (Finset.mem_univ k), ← Finset.mul_prod_erase _ _ (Finset.mem_univ k)]
  have hrest : ∏ j ∈ Finset.univ.erase k, ∑ ω, μ j ω * cons act ((l, v) :: h) j ω =
      ∏ j ∈ Finset.univ.erase k, ∑ ω, μ j ω * cons act h j ω := by
    apply Finset.prod_congr rfl
    intro j hj
    have hjk : k ≠ j := fun e => (Finset.mem_erase.mp hj).1 (e ▸ rfl)
    apply Finset.sum_congr rfl
    intro ω _
    simp only [cons, hact, if_neg hjk, mul_one]
  rw [hrest]
  have hfirst : ∑ ω, μ k ω * cons act ((l, v) :: h) k ω = μ k v := by
    simp only [cons, hact, if_pos rfl, cons_fresh act h k hk, one_mul]
    rw [Finset.sum_eq_single v]
    · simp
    · intro b _ hb; simp [hb]
    · simp
  have hk1 : ∑ ω, μ k ω * cons act h k ω = 1 := by
    simp only [cons_fresh act h k hk, mul_one]; exact hsum k
  rw [hfirst, hk1, one_mul]

/-- **Principle of deferred decisions** (general form with constraint weights). -/
theorem lazy_aux (hsum : ∀ k, ∑ ω, μ k ω = 1)
    (hfresh : ∀ h k l, act h = Act.read k l → k ∉ readSet act h) (T : ℕ) :
    ∀ (h : List (L × Ω)) (f : List (L × Ω) → ℝ),
      ∑ w : κ → Ω, (∏ j, μ j (w j)) * (∏ j, cons act h j (w j)) * f (run act w T h) =
        mass act μ h * EPc act (lazyKernel act μ) T h f := by
  induction T with
  | zero => intro h f; simp only [run, EPc]; exact sum_cylinder act μ h (f h)
  | succ T ih =>
    intro h f
    rcases hact : act h with _ | ⟨k, l⟩ | ⟨l, v⟩
    · simp only [run, EPc, hact]; exact sum_cylinder act μ h (f h)
    · -- read a fresh coordinate
      have hk := hfresh h k l hact
      have hrun : ∀ w : κ → Ω, run act w (T + 1) h = run act w T ((l, w k) :: h) := by
        intro w; simp only [run, hact]
      simp only [hrun]
      have hsplit : ∀ w : κ → Ω, (∏ j, μ j (w j)) * (∏ j, cons act h j (w j)) *
          f (run act w T ((l, w k) :: h)) =
          ∑ v, (∏ j, μ j (w j)) * (∏ j, cons act ((l, v) :: h) j (w j)) * f (run act w T ((l, v) :: h)) := by
        intro w
        rw [Finset.sum_eq_single (w k)]
        · rw [cons_read act h k l hact (w k) w]; simp
        · intro b _ hb
          rw [cons_read act h k l hact b w, if_neg (Ne.symm hb)]; ring
        · simp
      simp only [hsplit]
      rw [Finset.sum_comm]
      simp only [ih]
      simp only [EPc, hact, lazyKernel]
      rw [Fintype.sum_prod_type, Finset.mul_sum]
      rw [Finset.sum_eq_single l]
      · simp only [if_pos rfl]
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro v _
        rw [mass_read act μ hsum h k l hact hk v, if_pos trivial]; ring
      · intro b _ hb; simp [hb]
      · simp
    · -- emit a value determined by the records
      have hrun : ∀ w : κ → Ω, run act w (T + 1) h = run act w T ((l, v) :: h) := by
        intro w; simp only [run, hact]
      have hcons : ∀ j ω, cons act ((l, v) :: h) j ω = cons act h j ω := by
        intro j ω; simp [cons, hact]
      have hmass : mass act μ ((l, v) :: h) = mass act μ h := by
        unfold mass; simp only [hcons]
      simp only [hrun]
      have := ih ((l, v) :: h) f
      simp only [hcons] at this
      rw [this, hmass]
      simp only [EPc, hact, lazyKernel]
      rw [Finset.sum_eq_single (l, v)]
      · simp
      · intro b _ hb; simp [hb]
      · simp

/-- **Lazy sampling.** Running the procedure on a complete random field and running the sequential kernel
process give the same expectation for every function of the final records. -/
theorem lazy_sampling (hsum : ∀ k, ∑ ω, μ k ω = 1)
    (hfresh : ∀ h k l, act h = Act.read k l → k ∉ readSet act h) (T : ℕ) (f : List (L × Ω) → ℝ) :
    ∑ w : κ → Ω, (∏ j, μ j (w j)) * f (run act w T []) = EPc act (lazyKernel act μ) T [] f := by
  have := lazy_aux act μ hsum hfresh T [] f
  have hm : mass act μ [] = 1 := by
    unfold mass; simp only [cons, mul_one]; simp [hsum]
  simp only [cons, Finset.prod_const_one, mul_one, hm, one_mul] at this
  exact this
end

end HeteroBO
