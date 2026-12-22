"""Regression tests for statement building in SimulationProgram.

An unrecognised statement is a malformed program: it must raise, never be dropped
silently while the rest of the program is built.
"""

from types import SimpleNamespace

import pytest
from funcparserlib.lexer import Token

from cyprus.parser import StatementGroup
from cyprus.program import SimulationProgram


def _program() -> SimulationProgram:
    return SimulationProgram(SimpleNamespace(kids=[]))


def test_unknown_token_statement_is_rejected():
    statement = StatementGroup([Token("kw_unknown", "?")])

    with pytest.raises(ValueError, match="unknown statement token"):
        _program().execute_statement(statement)


def test_unknown_statement_node_is_rejected():
    statement = StatementGroup([object()])

    with pytest.raises(ValueError, match=r"unknown statement <"):
        _program().execute_statement(statement)
