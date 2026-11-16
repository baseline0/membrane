"""Core JAX functional kernels for PSystem state representation and parallel transitions."""

from __future__ import annotations

from typing import Any, NamedTuple

import jax
import jax.numpy as jnp


class PSystemState(NamedTuple):
    """Represents multi-membrane multiset configurations and rule states.

    Attributes:
        concentrations: Array of shape (num_membranes, num_species) representing object counts or concentrations.
        membrane_charges: Array of shape (num_membranes,) representing electrical/membrane polarization states.
        active_rules: Boolean or float mask of shape (num_membranes, num_rules) indicating enabled rules per membrane.
    """

    concentrations: jax.Array
    membrane_charges: jax.Array
    active_rules: jax.Array

    def replace(self, **kwargs: Any) -> PSystemState:
        """Return a copy of the state with replaced fields (functional update)."""
        return self._replace(**kwargs)


@jax.jit
def step_transition(
    state: PSystemState,
    stoichiometric_matrix: jax.Array,
    rate_constants: jax.Array,
) -> PSystemState:
    """Executes a maximal parallel multiset rewriting step under jax.jit.

    Args:
        state: Current PSystemState instance.
        stoichiometric_matrix: Matrix describing rule consumption/production of shape (num_rules, num_species).
        rate_constants: Kinetic rates or execution probabilities per rule of shape (num_rules,) or (num_membranes, num_rules).

    Returns:
        Updated PSystemState after applying parallel rewriting rules.
    """
    # Compute rule firings based on available membrane concentrations and active masks
    # (Functional purity: zero in-place mutations, static shapes guaranteed)
    species_presence = jnp.minimum(1.0, jnp.sum(state.concentrations, axis=-1, keepdims=True))
    fluxes = state.active_rules * rate_constants * species_presence

    if stoichiometric_matrix.ndim == 3:
        # Per-membrane stoichiometric matrix: (num_membranes, num_rules, num_species)
        delta = jnp.einsum("mr,mrs->ms", fluxes, stoichiometric_matrix)
    else:
        # Shared stoichiometric matrix: (num_rules, num_species)
        delta = jnp.matmul(fluxes, stoichiometric_matrix)

    new_concentrations = jnp.maximum(0.0, state.concentrations + delta)
    return state.replace(concentrations=new_concentrations)
