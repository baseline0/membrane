# Lean pilot: Tier 2 counting-threshold decision

Scope: exactly one general Lean 4 theorem for the already-accepted decision in
`docs/psystems/TIER2-counting-threshold.md` (binding lines 8-32, 43-59), with a
claim binding and a generated audit. The Python conformance test is
`tests/unit/test_psystem_tier2_threshold.py`. No benchmark, quantum, or CI
change is part of this pilot.

## Proof

Module `Membrane.Tier2.CountingThreshold` in
`lean/Membrane/Tier2/CountingThreshold.lean`:

```lean
theorem counting_threshold_decides {k n : Nat} (hk : 0 < k) :
    n / k > 0 ↔ k <= n
```

A companion lemma `counting_threshold_residual` records
`n = (n / k) * k + n % k`, the residual `a` count asserted by the Python test.
Both proofs use only core `Nat` lemmas (`Nat.div_pos_iff`, `Nat.div_add_mod'`),
so the project has no Mathlib dependency and needs no network fetch.

## Claim binding and audit

`lean/claims.yaml` binds `TIER2-COUNT-01` to the declaration name and file, the
spec lines above, and the unit test path. `scripts/lean_audit.py` generates
`lean/evidence/lean/audit.json` from that binding:

- static declaration/kind and forbidden-token checks over the proof file;
- an external `lake env lean` compilation gate (exit code and `sorryAx` scan);
- an external `#print axioms` gate against the declared allowlist;
- SHA-256 of the exact proof file bytes;
- `PASS` with empty `blockers` only when at least one real declaration is
  audited and every gate passes.

Run locally from the repo root with `just lean-gauntlet`. No CI workflow is
modified.

## Caveats

- An audit with zero declarations is a blocker, so it cannot pass vacuously.
- `statement_binding: exact` is declarative: the script does not prove semantic
  equivalence between the Lean statement and the prose spec.
- The audit reaches compilation and axiom hygiene only; it claims nothing about
  empirical benchmarks or quantum behaviour.
- `audit.git_sha` is `HEAD` at generation time (before the pilot commit); the
  per-declaration `lean_file_sha256` pins the exact proof source audited.
