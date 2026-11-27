"""Tests verifying that docs/tutorial.md doctests execute cleanly."""

import doctest

import pytest

from malta.constants import REPO_ROOT


@pytest.mark.unit
def test_tutorial_doctests():
    tutorial_path = REPO_ROOT / "docs" / "tutorial.md"
    assert tutorial_path.exists(), f"Missing tutorial at {tutorial_path}"
    results = doctest.testfile(str(tutorial_path), module_relative=False)
    assert results.failed == 0, f"Doctest failed in docs/tutorial.md: {results.failed} failures"
    assert results.attempted > 0, "No doctests were executed in docs/tutorial.md"
