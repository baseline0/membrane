"""Malta: P-system simulation and benchmarking.

The discrete P-system engine is in malta.psystem (see docs/psystems/SPEC-v1.md).
The JAX-native vectorized engine and continuous ODE relaxation is in malta.jax_engine.
The benchmark harness and optimisation code are in their own modules, outside the engine.
"""

__version__ = "0.2.0"
