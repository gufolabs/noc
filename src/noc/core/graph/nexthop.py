# ----------------------------------------------------------------------
# Graph route next hop detection
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Iterator

# Third-party modules
from networkx import Graph, NetworkXNoPath, shortest_path
from networkx.classes.filters import hide_nodes
from networkx.classes.graphviews import subgraph_view


def iter_next_hops(
    G: Graph, source: int | str, target: int | str
) -> Iterator[tuple[int | str, int]]:
    """
    Yields next hops (direct neighbors of `source` on the possible paths to `target`)
    and shortest path lengths

    Args:
        G: nx.Graph instance
        source: Source node
        target: Destination node
    Returns:
        Yields (neighbor, path length)
    """
    # Exclude source node from path calculations
    Gv = subgraph_view(G, filter_node=hide_nodes([source]))
    # Calculate shortest path from each neighbors to target
    # Do not allow passing from source
    for hop in G[source]:
        if target == hop:
            yield hop, 2  # Direct next hop
            continue
        try:
            p = shortest_path(Gv, source=hop, target=target)
        except NetworkXNoPath:
            continue
        yield hop, len(p) + 1
