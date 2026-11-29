namespace Membrane.Tier2.CountingThreshold

/-!
Tier 2 counting-threshold decision, traced to the accepted spec
`docs/psystems/TIER2-counting-threshold.md` (sections 1-4 and 6; binding lines
8-32, 43-59). Under `output: count` the number of `y` objects in the skin is
`n / k`: each full group `a^k` fires once, so at least one `y` exists exactly
when a full group fits, i.e. `k <= n`. The Python counterpart is
`tests/unit/test_psystem_tier2_threshold.py`.
-/

/-- The count is positive exactly when the threshold is met. -/
theorem counting_threshold_decides {k n : Nat} (hk : 0 < k) :
    n / k > 0 ↔ k <= n := by
  constructor
  · intro h
    exact (Nat.div_pos_iff.mp h).2
  · intro h
    exact Nat.div_pos_iff.mpr ⟨hk, h⟩

/-- Residual `a` copies after maximal firing of `a^k -> y` (spec section 6;
    pinned by `final["0"]["a"] == n % k` in the Python conformance test). -/
theorem counting_threshold_residual (k n : Nat) :
    n = (n / k) * k + n % k := by
  exact (Nat.div_add_mod' n k).symm

end Membrane.Tier2.CountingThreshold
