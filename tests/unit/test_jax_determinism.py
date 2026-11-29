"""CPU-forced bitwise determinism check for the opt-in JAX sandbox.

`src/malta/jax_engine/` is an opt-in continuous/ODE relaxation sandbox, not the
v1 semantics in `src/malta/psystem/`. JAX is deliberately imported only in a
child interpreter: the parent pytest process may already have imported JAX
(e.g. `tests/unit/test_jax_engine.py`), which would make an in-process setting
of `JAX_PLATFORMS` too late to take effect. The child sets `JAX_PLATFORMS=cpu`
before its first JAX import, so no GPU/VRAM allocation is involved.
"""

from __future__ import annotations

import os
import subprocess
import sys
import textwrap

from malta.constants import REPO_ROOT

_SRC = REPO_ROOT / "src"

_CHILD_SOURCE = textwrap.dedent(
    """
    import os

    # Must precede every JAX import; a fresh interpreter is used so an earlier
    # in-process JAX import cannot defeat this setting.
    os.environ["JAX_PLATFORMS"] = "cpu"

    import numpy as np
    import jax
    import jax.numpy as jnp

    from malta.jax_engine.core import PSystemState, step_transition

    devices = jax.devices()
    assert all(device.platform == "cpu" for device in devices), devices

    state = PSystemState(
        concentrations=jnp.array([[5.0, 2.0, 1.0], [1.0, 3.0, 0.5]], dtype=jnp.float32),
        membrane_charges=jnp.array([0.0, 1.0], dtype=jnp.float32),
        active_rules=jnp.array([[1.0, 0.0], [1.0, 1.0]], dtype=jnp.float32),
    )
    stoichiometry = jnp.array(
        [[-1.0, 1.0, 0.0], [0.0, -1.0, 1.0]],
        dtype=jnp.float32,
    )
    rate_constants = jnp.array([0.5, 0.25], dtype=jnp.float32)

    # step_transition is decorated with @jax.jit (src/malta/jax_engine/core.py:29).
    outputs = [
        np.asarray(step_transition(state, stoichiometry, rate_constants).concentrations)
        for _ in range(3)
    ]
    first = outputs[0].tobytes()
    for other in outputs[1:]:
        assert other.tobytes() == first, "jax.jit kernel output changed between calls"
    print("JAX_DETERMINISM_OK")
    """
)


def test_jax_jit_kernel_is_bitwise_deterministic_on_cpu() -> None:
    env = os.environ.copy()
    env["JAX_PLATFORMS"] = "cpu"
    inherited_pythonpath = env.get("PYTHONPATH")
    env["PYTHONPATH"] = str(_SRC) + (os.pathsep + inherited_pythonpath if inherited_pythonpath else "")

    completed = subprocess.run(
        [sys.executable, "-c", _CHILD_SOURCE],
        cwd=str(REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, (
        f"CPU-forced JAX determinism child failed:\nstdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
    )
    assert "JAX_DETERMINISM_OK" in completed.stdout
