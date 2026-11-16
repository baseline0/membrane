"""Continuous mass-action ODE relaxation and RK4 integration kernels in JAX."""

from __future__ import annotations

import jax
import jax.numpy as jnp


@jax.jit
def mass_action_rhs(
    concentrations: jax.Array,
    rate_constants: jax.Array,
    stoichiometric_matrix: jax.Array,
    reactant_matrix: jax.Array | None = None,
) -> jax.Array:
    """Computes the time derivative (dC/dt) for mass-action chemical kinetics.

    Args:
        concentrations: Array of shape (num_species,) or (num_membranes, num_species).
        rate_constants: Kinetic rate parameters for each reaction rule of shape (num_rules,).
        stoichiometric_matrix: Matrix mapping rule fluxes to net species changes of shape (num_rules, num_species).
        reactant_matrix: Optional reactant order matrix of shape (num_rules, num_species).
            If omitted, standard pooled mass-action flux is used.

    Returns:
        Rate of change vector matching the shape of concentrations.
    """
    is_1d = concentrations.ndim == 1
    c = jnp.expand_dims(concentrations, 0) if is_1d else concentrations  # (M, S)
    clamped = jnp.maximum(0.0, c)

    if reactant_matrix is not None:
        # Exact mass-action kinetics: flux_r = k_r * prod_s (c_s ** order_{r, s})
        # Log-space computation for numerical stability
        eps = 1e-12
        log_c = jnp.log(clamped + eps)  # (M, S)
        log_flux = jnp.einsum("ms,rs->mr", log_c, reactant_matrix) + jnp.log(jnp.maximum(eps, rate_constants))
        fluxes = jnp.exp(log_flux)  # (M, R)
    else:
        # Simplified mass-action flux approximation: product of reactant concentrations weighted by rate
        pooled = jnp.prod(clamped, axis=-1, keepdims=True)  # (M, 1)
        fluxes = rate_constants * pooled  # (M, R) if rate_constants is (R,)

    deriv = jnp.matmul(fluxes, stoichiometric_matrix)  # (M, S)
    return deriv[0] if is_1d else deriv


@jax.jit
def rk4_step(
    concentrations: jax.Array,
    dt: float,
    rate_constants: jax.Array,
    stoichiometric_matrix: jax.Array,
    reactant_matrix: jax.Array | None = None,
) -> jax.Array:
    """Performs a single Runge-Kutta 4th-order (RK4) integration step.

    Args:
        concentrations: Current multiset concentration state vector.
        dt: Time step size.
        rate_constants: Kinetic rates of shape (num_rules,).
        stoichiometric_matrix: Stoichiometry array of shape (num_rules, num_species).
        reactant_matrix: Optional reactant order matrix of shape (num_rules, num_species).

    Returns:
        Updated concentrations after time interval dt.
    """
    k1 = mass_action_rhs(concentrations, rate_constants, stoichiometric_matrix, reactant_matrix)
    k2 = mass_action_rhs(concentrations + 0.5 * dt * k1, rate_constants, stoichiometric_matrix, reactant_matrix)
    k3 = mass_action_rhs(concentrations + 0.5 * dt * k2, rate_constants, stoichiometric_matrix, reactant_matrix)
    k4 = mass_action_rhs(concentrations + dt * k3, rate_constants, stoichiometric_matrix, reactant_matrix)

    new_concentrations = concentrations + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return jnp.maximum(0.0, new_concentrations)


def compute_relaxation_gradient(
    concentrations: jax.Array,
    target_concentrations: jax.Array,
    rate_constants: jax.Array,
    stoichiometric_matrix: jax.Array,
    dt: float = 0.01,
) -> tuple[jax.Array, jax.Array]:
    """Computes loss and gradients with respect to rate constants via jax.grad.

    Useful for parameter optimization and gradient-based relaxation toward target attractors.

    Args:
        concentrations: Current state vector.
        target_concentrations: Desired attractor state vector.
        rate_constants: Initial kinetic rates parameter vector.
        stoichiometric_matrix: Stoichiometric matrix.
        dt: Integration time step size.

    Returns:
        Tuple of (scalar_loss, gradient_array_wrt_rate_constants).
    """

    def loss_fn(rates: jax.Array) -> jax.Array:
        predicted = rk4_step(concentrations, dt, rates, stoichiometric_matrix)
        return jnp.sum((predicted - target_concentrations) ** 2)

    loss_value = loss_fn(rate_constants)
    grad_fn = jax.grad(loss_fn)
    grads = grad_fn(rate_constants)
    return loss_value, grads
