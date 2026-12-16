import Lake
open Lake DSL

package «heterobo» where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.19.0"

@[default_target]
lean_lib «HeteroBO» where
  globs := #[.submodules `HeteroBO]
