# ----------------------------------------------------------------------
# noc.core.topology.layout.spring unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import math

# Third-party modules
import networkx as nx

# NOC modules
from noc.core.topology.layout.spring import fruchterman_reingold_layout


def test_fruchterman_reingold_layout() -> None:
    G = nx.path_graph(4)
    pos = fruchterman_reingold_layout(G)
    assert set(pos) == set(G.nodes)
    for p in pos.values():
        assert len(p) == 2
        assert all(math.isfinite(c) for c in p)
