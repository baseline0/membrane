# Parity receipts and citation status

This page records which membrane benchmark results have a reproducibility receipt and which must not be cited. The receipts live in `baseline0-content/papers/qips-optimization/results/`; that repo owns the paper, this page only points to the evidence.

## Reproducible parity check

The parity config checks that the experiment driver reproduces the legacy benchmark script byte for byte. It is deliberately small: PSO only, one CEC2017 function, two seeds and 100 generations at 10D (a shared budget of 2020 evaluations). GA is excluded because it fails the suite's bounds validator on the reference function; the parity check is **not a paper result**.

| Receipt field | Value |
|---|---|
| Status | `citable` for the parity check only |
| Output | `working/runs/parity/summary.csv` |
| SHA-256 | `2d233794184e235e2514e7a7a1a0c13ec080924a63651fc88115d22a1071ff3f` |
| Golden hash | the same value, from the retired `run.py` on the same config |
| Worktree | clean; unpinned commits were not allowed |
| Current run pin | membrane `f4d55a1adcf01246e9046f982034ad7a871030c2` |
| Earlier golden pin | membrane `30da6ece23848591b5e86646ffa2c1cfa836facd` |

The earlier pin appears in the golden fixture and in the first parity note; the later run manifest records the newer pin with the same hash. Both are stated here so a reader does not mistake the change of pin for a change of result. The original note ran from a scratch clone specifically because the primary checkout was being used by another session; reproduce from a clean pinned clone, not from a working checkout with unrelated changes.

## Do not cite

The qips-optimization `main` run is marked `suspect` in its results manifest. Its GA error is identical across all five measured functions (mean optimum error about 109.5 with standard deviation about 72.86), which is not a plausible optimiser result; the same bytes appear in membrane's committed example CSV. The driver reproduces that output exactly, so the defect is upstream of the driver. PSO reached the optimum on every function in that run, but the run as a whole is still not citable.

The open question is tracked as `work-e2514bd40f2f` (membrane GA investigation). Until it lands, any paper or dashboard that quotes GA numbers from this family must label them `suspect / do-not-cite`.

## Evidence sources

- `baseline0-content/papers/qips-optimization/results/qips-optimization-parity.run.json` — current citable parity receipt, including the membrane pin and output hash.
- `baseline0-content/papers/qips-optimization/results/parity-membrane-pin-2026-11-06.md` — original parity note and the earlier pin.
- `baseline0-content/papers/qips-optimization/results/manifest.yaml` — status of the `main` run.
- `baseline0-content/papers/qips-optimization/experiments/configs/parity.yaml` — parity scope and budget.
- `tool-experiment-driver/tests/golden/qips-parity.json` — golden hash and earlier pin.

None of these files are copied into this repo; follow the links in the owning repos when the receipts need to be re-verified.
