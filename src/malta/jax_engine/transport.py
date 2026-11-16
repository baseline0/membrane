"""Boundary symport and antiport transport kernels in JAX."""

from __future__ import annotations

import jax
import jax.numpy as jnp


@jax.jit
def symport_step(
    concentrations: jax.Array,
    transport_matrix: jax.Array,
    permeability: jax.Array,
) -> jax.Array:
    """Executes vectorized symport transport across membrane boundaries.

    In symport transport, species move across membrane boundaries according
    to directed permeability graphs without mandatory reciprocal exchange.

    Args:
        concentrations: Array of shape (num_membranes, num_species).
        transport_matrix: Adjacency/connectivity matrix of shape (num_membranes, num_membranes)
            where entry (i, j) indicates directed boundary flow from membrane i to j.
        permeability: Per-species diffusion/transport coefficients of shape (num_species,).

    Returns:
        Updated concentrations array of shape (num_membranes, num_species).
    """
    # Directed outbound flows from membrane i: out_flux[i, s] = concentrations[i, s] * sum_j(transport_matrix[i, j]) * permeability[s]
    out_flux = concentrations * (jnp.sum(transport_matrix, axis=1, keepdims=True) * permeability)
    # Inbound flows to membrane j from all connected membranes i:
    in_flux = jnp.einsum("ij,is,s->js", transport_matrix, concentrations, permeability)
    net_change = in_flux - out_flux
    return jnp.maximum(0.0, concentrations + net_change)


@jax.jit
def antiport_step(
    concentrations: jax.Array,
    donor_idx: int,
    receiver_idx: int,
    species_out_idx: int,
    species_in_idx: int,
    rate: float,
) -> jax.Array:
    """Executes a coupled antiport transport step across a single membrane boundary.

    Antiport couples the egress of species_out from donor to receiver with
    the reciprocal ingress of species_in from receiver to donor.

    Args:
        concentrations: Array of shape (num_membranes, num_species).
        donor_idx: Index of donor membrane.
        receiver_idx: Index of receiver membrane.
        species_out_idx: Index of species moving donor -> receiver.
        species_in_idx: Index of species moving receiver -> donor.
        rate: Transport reaction rate / coupling constant.

    Returns:
        Updated concentrations array of shape (num_membranes, num_species).
    """
    donor_avail = concentrations[donor_idx, species_out_idx]
    receiver_avail = concentrations[receiver_idx, species_in_idx]
    # Transport flux bounded by availability of both coupled species
    flux = rate * jnp.minimum(donor_avail, receiver_avail)

    updated = concentrations
    updated = updated.at[donor_idx, species_out_idx].add(-flux)
    updated = updated.at[receiver_idx, species_out_idx].add(flux)
    updated = updated.at[receiver_idx, species_in_idx].add(-flux)
    updated = updated.at[donor_idx, species_in_idx].add(flux)

    return jnp.maximum(0.0, updated)
