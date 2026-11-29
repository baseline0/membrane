import Lake
open Lake DSL

package «membrane»

-- Core-only Lean project for the Tier 2 counting-threshold pilot.
-- No Mathlib dependency: the proofs use Nat lemmas from the toolchain's Init library.
@[default_target]
lean_lib «Membrane» where
  roots := #[`Membrane]
