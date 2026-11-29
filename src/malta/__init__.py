"""Malta: P-system simulation and benchmarking.

The implemented v1 discrete engine is malta.psystem (src/malta/psystem; see
docs/psystems/SPEC-v1.md). malta.jax_engine (src/malta/jax_engine) is an opt-in
continuous/ODE relaxation sandbox: it does not implement v1 semantics and is
not part of the benchmark receipt path. The benchmark harness and optimisation
code are in their own modules, outside the engine.
"""

__version__ = "0.2.0"
