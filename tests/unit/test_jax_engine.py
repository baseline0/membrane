"""Unit tests for malta.jax_engine modules."""

import jax
import jax.numpy as jnp
import pytest

from malta.jax_engine import (
    PresheafMapping,
    PSystemState,
    antiport_step,
    apply_restriction,
    compute_relaxation_gradient,
    detect_fixed_point,
    detect_limit_cycle,
    mass_action_rhs,
    rk4_step,
    rollout_trajectory,
    step_transition,
    symport_step,
    verify_cmon_axioms,
)


@pytest.mark.unit
def test_psystem_state_init_and_replace():
    concentrations = jnp.array([[5.0, 2.0], [1.0, 3.0]])
    charges = jnp.array([0.0, 1.0])
    active_rules = jnp.array([[1.0, 0.0], [1.0, 1.0]])

    state = PSystemState(
        concentrations=concentrations,
        membrane_charges=charges,
        active_rules=active_rules,
    )

    assert state.concentrations.shape == (2, 2)
    new_state = state.replace(membrane_charges=jnp.array([1.0, -1.0]))
    assert jnp.array_equal(new_state.membrane_charges, jnp.array([1.0, -1.0]))
    assert jnp.array_equal(new_state.concentrations, concentrations)


@pytest.mark.unit
def test_step_transition_discrete_shared():
    # 2 membranes, 3 species (A, B, C), 2 rules
    # Rule 0: A -> B + C  (delta = [-1, 1, 1])
    # Rule 1: B -> C      (delta = [0, -1, 1])
    stoichiometry = jnp.array(
        [
            [-1.0, 1.0, 1.0],
            [0.0, -1.0, 1.0],
        ]
    )
    rate_constants = jnp.array([0.5, 0.2])

    concentrations = jnp.array(
        [
            [10.0, 0.0, 0.0],
            [4.0, 2.0, 1.0],
        ]
    )
    active_rules = jnp.array(
        [
            [1.0, 0.0],
            [1.0, 1.0],
        ]
    )
    state = PSystemState(
        concentrations=concentrations,
        membrane_charges=jnp.zeros(2),
        active_rules=active_rules,
    )

    next_state = step_transition(state, stoichiometry, rate_constants)
    assert next_state.concentrations.shape == (2, 3)
    # Check that concentrations stay non-negative
    assert jnp.all(next_state.concentrations >= 0.0)
    # In membrane 0: species A should decrease, B and C should increase
    assert next_state.concentrations[0, 0] < 10.0
    assert next_state.concentrations[0, 1] > 0.0
    assert next_state.concentrations[0, 2] > 0.0


@pytest.mark.unit
def test_step_transition_per_membrane_matrix():
    # Per-membrane stoichiometric matrix: (M, R, S) = (2, 1, 2)
    stoichiometry = jnp.array(
        [
            [[-1.0, 1.0]],
            [[1.0, -1.0]],
        ]
    )
    rate_constants = jnp.array([[0.5], [0.5]])
    state = PSystemState(
        concentrations=jnp.array([[10.0, 0.0], [0.0, 10.0]]),
        membrane_charges=jnp.zeros(2),
        active_rules=jnp.ones((2, 1)),
    )
    next_state = step_transition(state, stoichiometry, rate_constants)
    assert next_state.concentrations[0, 0] == 9.5
    assert next_state.concentrations[0, 1] == 0.5
    assert next_state.concentrations[1, 0] == 0.5
    assert next_state.concentrations[1, 1] == 9.5


@pytest.mark.unit
def test_symport_step():
    # 2 membranes, 2 species. Flow from 0 -> 1
    transport = jnp.array(
        [
            [0.0, 1.0],
            [0.0, 0.0],
        ]
    )
    permeability = jnp.array([0.1, 0.2])
    concentrations = jnp.array(
        [
            [10.0, 20.0],
            [0.0, 0.0],
        ]
    )
    new_c = symport_step(concentrations, transport, permeability)
    assert new_c[0, 0] == 9.0
    assert new_c[1, 0] == 1.0
    assert new_c[0, 1] == 16.0
    assert new_c[1, 1] == 4.0
    # Mass conservation in closed transport
    assert jnp.isclose(jnp.sum(new_c), jnp.sum(concentrations))


@pytest.mark.unit
def test_antiport_step():
    # 2 membranes, 2 species: donor 0 gives species 0, receiver 1 gives species 1
    concentrations = jnp.array(
        [
            [10.0, 0.0],
            [0.0, 10.0],
        ]
    )
    new_c = antiport_step(
        concentrations,
        donor_idx=0,
        receiver_idx=1,
        species_out_idx=0,
        species_in_idx=1,
        rate=0.5,
    )
    # Transferred 5 units of species 0 to membrane 1, and 5 units of species 1 to membrane 0
    assert new_c[0, 0] == 5.0
    assert new_c[1, 0] == 5.0
    assert new_c[0, 1] == 5.0
    assert new_c[1, 1] == 5.0
    # Mass conservation per species
    assert jnp.isclose(jnp.sum(new_c[:, 0]), 10.0)
    assert jnp.isclose(jnp.sum(new_c[:, 1]), 10.0)


@pytest.mark.unit
def test_mass_action_rhs_and_rk4():
    # 1D concentration vector of 2 species
    concentrations = jnp.array([2.0, 3.0])
    rate_constants = jnp.array([0.1])
    stoichiometry = jnp.array([[-1.0, 1.0]])

    rhs = mass_action_rhs(concentrations, rate_constants, stoichiometry)
    assert rhs.shape == (2,)

    # Test RK4 single step
    next_c = rk4_step(concentrations, 0.01, rate_constants, stoichiometry)
    assert next_c.shape == (2,)
    assert next_c[0] < concentrations[0]
    assert next_c[1] > concentrations[1]


@pytest.mark.unit
def test_compute_relaxation_gradient():
    concentrations = jnp.array([2.0, 3.0])
    target = jnp.array([1.5, 3.5])
    rates = jnp.array([0.1])
    stoichiometry = jnp.array([[-1.0, 1.0]])

    loss, grads = compute_relaxation_gradient(concentrations, target, rates, stoichiometry, dt=0.05)
    assert loss >= 0.0
    assert grads.shape == rates.shape
    assert not jnp.isnan(grads).any()


@pytest.mark.unit
def test_attractor_rollout_and_detection():
    init_conc = jnp.array([1.0, 0.0])
    # Decay reaction: species 0 -> species 1
    rates = jnp.array([0.0])  # Zero rate => stationary fixed point
    stoichiometry = jnp.array([[-1.0, 1.0]])

    traj = rollout_trajectory(init_conc, 5, rates, stoichiometry, dt=0.01)
    assert traj.shape == (5, 2)

    is_converged, final_state = detect_fixed_point(traj, tolerance=1e-5)
    assert bool(is_converged) is True
    assert jnp.allclose(final_state, init_conc)


@pytest.mark.unit
def test_limit_cycle_detection():
    # Synthetic periodic trajectory with period 2
    step1 = jnp.array([1.0, 0.0])
    step2 = jnp.array([0.0, 1.0])
    traj = jnp.array([step1, step2, step1, step2, step1, step2])

    has_cycle, period = detect_limit_cycle(traj, max_period=4, tolerance=1e-5)
    assert bool(has_cycle) is True
    assert int(period) == 2


@pytest.mark.unit
def test_stacks_bridge_presheaf_and_axioms():
    # Restriction matrix mapping 3 species in V down to 2 species in U
    restriction = jnp.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ]
    )
    mapping = PresheafMapping(restriction_matrix=restriction)

    section = jnp.array([5.0, 3.0, 9.0])
    restricted = apply_restriction(mapping, section)
    assert restricted.shape == (2,)
    assert jnp.array_equal(restricted, jnp.array([5.0, 3.0]))

    # Test CMon axioms
    a = jnp.array([1.0, 2.0])
    b = jnp.array([3.0, 4.0])
    c = jnp.array([5.0, 6.0])
    zero = jnp.zeros(2)
    assert bool(verify_cmon_axioms(a, b, c, zero)) is True


@pytest.mark.unit
def test_vmap_compatibility():
    # Test vmap over batch of states
    batch_size = 4
    init_batch = jnp.zeros((batch_size, 2, 2))
    rates = jnp.array([0.1])
    stoich = jnp.array([[-1.0, 1.0]])

    def run_one(c):
        return rk4_step(c, 0.01, rates, stoich)

    batch_res = jax.vmap(run_one)(init_batch)
    assert batch_res.shape == (batch_size, 2, 2)
