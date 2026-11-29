# Membrane Computing Framework Roadmap & Backlog

> Looking to contribute or dispatch a task? Pick an item from **Next Up (Ready for Contribution)** or reference its item ID when enqueuing to nightshift.

## Contribution Workflow
To claim an item for manual contribution or dispatch to an automated worker:
1. Verify the item is in **Next Up** and has not been claimed.
2. For agent execution, create or reference a canonical WorkItem with the repository and roadmap ID (`fleet-ops work-item create ... --roadmap-id mem-...`); only the owner authorizes intake and dispatch.
3. Ensure all tests in `tests/` pass and pre-commit checks pass before merging.

---

## 🟢 Active (In Progress)

- None. The former `pub-012` item is complete in `baseline0-content` (see Landed).

---

## 🟡 Next Up (Ready for Contribution)

- None currently. New work enters through the canonical WorkItem store; the `mem-quantum-spike` spike is drafted as triage WorkItem `work-2ee47c30` and awaits owner authorization.

---

## ✅ Landed (verified on origin/main)

- [x] **Technical Whitepaper Artifacts (pub-012)** <!-- id: mem-pub-012 -->
  - **Where it landed:** `baseline0-content/papers/qips-optimization/` (`build_paper.py`, `presentation.typ`, `generated/formula_index_*.typ`); WorkItem `work-c05984e9fcce` is `merged`.
  - The old `paper/` scope and `just paper-all` recipe do not exist in this repository.

- [x] **Tier 2 Counting-Threshold Spec Implementation** <!-- id: mem-tier2-spec -->
  - `5f1cf3c` accepted `docs/psystems/TIER2-counting-threshold.md`; `b828b71` added `src/malta/psystem/threshold.py` and boundary tests in `tests/unit/test_psystem_tier2_threshold.py`.

- [x] **CEC2017 Benchmark Evaluation Harness** <!-- id: mem-cec2017-eval -->
  - `9684b05` landed evaluation documentation and parity receipts (`docs/benchmarks/PARITY.md`); the export format is `docs/BENCHMARK_METRICS_FORMAT.md`.
  - The receipt is citable for the parity check only; the GA anomaly remains deferred under WorkItem `work-e2514bd40f2f`.

- [x] **Community Contribution Guide and Documentation Polish** <!-- id: mem-docs-contrib -->
  - `5e7c367` landed `CONTRIBUTING.md`, executable tutorial doctests (`tests/unit/test_tutorial_doctest.py`), and gate wiring.
  - WorkItem `work-910f3041e184` reconciled against verified `origin/main` commit `9684b05`.

---

## 🔵 Later / Horizon

- [ ] **Release Membrane v1.5** <!-- id: mem-release-v15 -->
  - **Scope:** Package metadata, release notes, and publication package
  - **Context:** Strategic open-source deliverable [roadmap: oss-001].
  - **Acceptance Criteria:** Conference presentation materials, verified benchmark datasets, and methodology blog compiled for public release.
  - **Status:** Package, tutorial, and benchmark documentation have landed; the public-release methodology blog is not yet evidenced.
  - **Complexity:** High (1 week)

- [ ] **Quantum Membrane Hybrids Spikes** <!-- id: mem-quantum-spike -->
  - **Scope:** `docs/quantum/`
  - **Acceptance Criteria:** Formalize mathematical mappings between membrane transition states and quantum walk state vectors.
  - **Status:** Triage WorkItem `work-2ee47c30` drafted with explicit outcome and criteria; not authorized or dispatched.
  - **Complexity:** Research Spike
