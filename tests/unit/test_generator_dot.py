"""Regression tests for dot-to-PNG conversion.

The conversion must render the file it is given and must never hide a dot failure.
"""

import os
import subprocess

import pytest

from cyprus.generator import convert_dot_to_png


def test_convert_dot_to_png_renders_the_given_file(monkeypatch):
    calls = []

    def fake_run(command, check=False):
        calls.append((command, check))

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(os, "system", lambda command: pytest.fail(f"shell egress: {command}"))

    convert_dot_to_png("diagram.dot")

    assert calls == [(["dot", "-Tpng", "diagram.dot", "-o", "diagram.png"], True)]


def test_convert_dot_to_png_propagates_dot_failure(monkeypatch):
    monkeypatch.setattr(os, "system", lambda command: 0)

    def failing_run(command, check=False):
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(subprocess, "run", failing_run)

    with pytest.raises(subprocess.CalledProcessError):
        convert_dot_to_png("diagram.dot")
