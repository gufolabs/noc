# ----------------------------------------------------------------------
# Test StateNode
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, cast

# Third-party modules
import pytest

from .util import NodeCDAG


@pytest.mark.parametrize("value", [1, 1.0, 5])
def test_state_node(value: int) -> None:
    state = {}
    cdag = NodeCDAG("state", state=state)
    cdag.activate("x", value)
    ns = cast("Any", cdag.get_node().get_state())
    assert ns.value == value
    state = cdag.get_changed_state()
    assert state
    assert ("node", "state") in state
    assert "value" in state[("node", "state")]
    assert state[("node", "state")]["value"] == value
