"""JAX-native P-system simulation, transport, continuous ODE relaxation, and category-theoretic bridge."""

from malta.jax_engine.attractor import (
    detect_fixed_point,
    detect_limit_cycle,
    rollout_trajectory,
)
from malta.jax_engine.continuous import (
    compute_relaxation_gradient,
    mass_action_rhs,
    rk4_step,
)
from malta.jax_engine.core import (
    PSystemState,
    step_transition,
)
from malta.jax_engine.stacks_bridge import (
    PresheafMapping,
    apply_restriction,
    verify_cmon_axioms,
)
from malta.jax_engine.transport import (
    antiport_step,
    symport_step,
)

__all__ = [
    "PSystemState",
    "antiport_step",
    "apply_restriction",
    "compute_relaxation_gradient",
    "detect_fixed_point",
    "detect_limit_cycle",
    "mass_action_rhs",
    "PresheafMapping",
    "rk4_step",
    "rollout_trajectory",
    "step_transition",
    "symport_step",
    "verify_cmon_axioms",
]
