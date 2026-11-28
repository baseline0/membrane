# Benchmark evaluation

This directory is the stable entry point for how membrane benchmarks are run, validated and cited. It links to the executable sources; it does not duplicate them.

## What is measured

The benchmark harness runs optimisers against CEC2017 functions at a fixed dimension and seed set. Each run records the objective value for a function and algorithm pair, then summarises the mean, standard deviation and best value across seeds. The suite, algorithms and budgets are defined in code and in the experiment configs, not in this page.

The reference experiment family used by the qips-optimization paper measures the first five functions at 10D in the suite's own order, with PSO and GA sharing one evaluation budget. That family is currently **suspect** for GA; see [PARITY.md](PARITY.md) before citing any number.

## Running a benchmark

| Recipe | Meaning |
|---|---|
| `just bench-example` | Fast demo: 3 seeds, 5 functions, 10D; writes to `scratch/bench` |
| `just bench-quick` | Medium run: 10 seeds, 10 functions, 30D |
| `just bench-full` | Full CEC2017 sweep: 30 seeds, 29 functions, 10D (slow) |
| `just bench-experiment SEEDS FUNCTIONS DIM` | Reproducible run: writes the CSV and a signed-off manifest to `out/` |
| `just bench-metrics` | Collects dashboard metrics from the committed example CSV |
| `just build-cec2017` | Builds the CEC2017 shared library needed by the gates and benchmarks |

Generated CSVs and manifests go to `scratch/bench` or `out/` and are not tracked. A committed reference artifact is compared against a new run with a 5% relative tolerance; a zero reference uses an absolute tolerance. `benchmarks.reproducibility_cli validate` checks one artifact and prints the checks; `write-manifest` records provenance beside a finished run.

## CEC2017 library caveat

`just build-cec2017` builds a **tracked stub** by default so a fresh checkout can run gates without external source. The real bound-constrained functions are built only when `CEC2017_SRC` points to a local copy of the upstream C distribution; upstream source and input data are non-redistributable and are never committed. Results produced with the stub are structural checks, not citable optimisation results. Name which library a run used when recording evidence.

## Further reading

- [Reproducible experiments guide](../EXPERIMENTS.md) — CLI options and output paths.
- [Benchmark metrics format](../BENCHMARK_METRICS_FORMAT.md) — dashboard export schema.
- [Parity and citation status](PARITY.md) — what is reproducible, what is do-not-cite.
- `src/benchmarks/DASHBOARD_METRICS.md` and `src/benchmarks/EXTENDING_BENCHMARKS.md` — metric and extension contracts in code.
