"""Regression tests for Environment state ownership.

Two environments must never alias the same mutable list: the assessed global_state
smell becomes a real cross-instance leak when constructor defaults are shared.
"""

import pytest

from cyprus.environment import Environment


@pytest.mark.parametrize("attribute", ["contents", "membranes", "rules"])
def test_environments_do_not_share_default_state(attribute):
    first = Environment()
    second = Environment()

    getattr(first, attribute).append(object())

    assert getattr(second, attribute) == []


def test_explicit_state_is_still_adopted():
    contents = ["a"]

    environment = Environment(contents=contents)

    assert environment.contents is contents
