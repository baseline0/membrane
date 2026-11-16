"""Category-theoretic Lean Stacks bridge mapping membrane posets to commutative monoids.

Formal Category-Theoretic Mapping:
    Let (Poset, <=) be the category of membrane inclusion domains, where objects are
    compartments U, V and morphisms are boundary containment embeddings i: U -> V.
    A membrane computing system defines a presheaf:
        F: Poset^op -> CMon
    assigning to each compartment U a commutative monoid F(U) ~= (N^d, +, 0) representing
    multiset configurations over the alphabet Sigma_d.

    For any boundary inclusion i: U -> V, the contravariant restriction morphism:
        rho_{V, U} = F(i): F(V) -> F(U)
    corresponds to boundary transport, projection, or symport/antiport filtration.
    This bridge aligns with Axiom Math's Lean Stacks repository (github.com/AxiomMath/Stacks)
    for formal verification of presheaves and stacks on topological posets.
"""

from __future__ import annotations

from typing import Any, NamedTuple

import jax
import jax.numpy as jnp


class PresheafMapping(NamedTuple):
    """Represents a presheaf F : Poset^op -> CMon mapping membrane containment to multiset monoids.

    Attributes:
        restriction_matrix: Linear map representing the presheaf restriction morphism (f^* : F(V) -> F(U)).
    """

    restriction_matrix: jax.Array

    def replace(self, **kwargs: Any) -> PresheafMapping:
        """Functional replacement."""
        return self._replace(**kwargs)


@jax.jit
def apply_restriction(mapping: PresheafMapping, section_data: jax.Array) -> jax.Array:
    """Applies a presheaf restriction morphism to a section over a membrane containment.

    Args:
        mapping: PresheafMapping containing the restriction matrix.
        section_data: Multiset section data over the larger domain of shape (..., num_species_v).

    Returns:
        Restricted section data in the target commutative monoid of shape (..., num_species_u).
    """
    return jnp.matmul(section_data, mapping.restriction_matrix.T)


@jax.jit
def verify_cmon_axioms(
    a: jax.Array,
    b: jax.Array,
    c: jax.Array,
    identity: jax.Array,
    tolerance: float = 1e-6,
) -> jax.Array:
    """Verifies commutative monoid axioms (associativity, commutativity, identity) for multiset operations.

    Args:
        a: First multiset tensor.
        b: Second multiset tensor.
        c: Third multiset tensor for associativity check.
        identity: Neutral element tensor (zeros).
        tolerance: Numerical precision threshold.

    Returns:
        Boolean scalar array (True if all monoid properties hold within tolerance).
    """
    # Commutativity: a + b == b + a
    comm_check = jnp.all(jnp.abs((a + b) - (b + a)) < tolerance)

    # Associativity: (a + b) + c == a + (b + c)
    assoc_check = jnp.all(jnp.abs(((a + b) + c) - (a + (b + c))) < tolerance)

    # Identity element law: a + 0 == a
    id_check = jnp.all(jnp.abs((a + identity) - a) < tolerance)

    return comm_check & assoc_check & id_check
