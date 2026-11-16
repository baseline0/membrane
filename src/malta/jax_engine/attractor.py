"""Attractor detection, trajectory rollout, and cycle classification in JAX."""

from __future__ import annotations

from functools import partial

import jax
import jax.numpy as jnp


@partial(jax.jit, static_argnames=("num_steps",))
def rollout_trajectory(
    initial_concentrations: jax.Array,
    num_steps: int,
    rate_constants: jax.Array,
    stoichiometric_matrix: jax.Array,
    dt: float = 0.01,
) -> jax.Array:
    """Rolls out a concentration trajectory over multiple steps using jax.lax.scan.

    Args:
        initial_concentrations: Starting multiset state vector (num_species,) or (num_membranes, num_species).
        num_steps: Static number of integration steps to simulate.
        rate_constants: Kinetic parameters of shape (num_rules,).
        stoichiometric_matrix: Stoichiometry matrix of shape (num_rules, num_species).
        dt: Integration step size.

    Returns:
        Array of shape (num_steps, ...) tracking state evolution over time.
    """

    def scan_fn(current_conc: jax.Array, _: None) -> tuple[jax.Array, jax.Array]:
        is_1d = current_conc.ndim == 1
        c = jnp.expand_dims(current_conc, 0) if is_1d else current_conc
        clamped = jnp.maximum(0.0, c)
        fluxes = rate_constants * jnp.prod(clamped, axis=-1, keepdims=True)
        delta = jnp.matmul(fluxes, stoichiometric_matrix)
        next_conc = jnp.maximum(0.0, current_conc + dt * (delta[0] if is_1d else delta))
        return next_conc, next_conc

    _, trajectory = jax.lax.scan(scan_fn, initial_concentrations, None, length=num_steps)
    return trajectory


@jax.jit
def detect_fixed_point(
    trajectory: jax.Array,
    tolerance: float = 1e-6,
) -> tuple[jax.Array, jax.Array]:
    """Detects whether a trajectory has converged to a stationary fixed point.

    Args:
        trajectory: History array of shape (num_steps, ...).
        tolerance: Threshold for delta between final consecutive steps.

    Returns:
        A tuple of (is_converged: bool scalar array, final_state).
    """
    final_state = trajectory[-1]
    penultimate_state = trajectory[-2] if trajectory.shape[0] > 1 else final_state
    diff = jnp.max(jnp.abs(final_state - penultimate_state))
    is_converged = diff < tolerance
    return is_converged, final_state


@partial(jax.jit, static_argnames=("max_period",))
def detect_limit_cycle(
    trajectory: jax.Array,
    max_period: int = 10,
    tolerance: float = 1e-5,
) -> tuple[jax.Array, jax.Array]:
    """Detects whether the trailing steps of a trajectory form a periodic limit cycle.

    Args:
        trajectory: History array of shape (num_steps, ...).
        max_period: Maximum cycle period to test.
        tolerance: Maximum difference norm to accept as cyclic return.

    Returns:
        Tuple of (is_cycle: bool scalar array, detected_period: int scalar array).
    """
    final_state = trajectory[-1]
    traj_len = trajectory.shape[0]

    # Check candidates for period p in 1..max_period
    def check_period(p: jax.Array | int) -> jax.Array:
        idx = jnp.maximum(0, traj_len - 1 - p)
        past_state = trajectory[idx]
        diff = jnp.max(jnp.abs(final_state - past_state))
        return (diff < tolerance) & (p + 1 < traj_len)

    periods = jnp.arange(1, max_period + 1)
    matches = jax.vmap(check_period)(periods)
    has_cycle = jnp.any(matches)
    # First matching period, or 0 if none
    first_period = jnp.where(has_cycle, jnp.argmax(matches) + 1, 0)
    return has_cycle, first_period
