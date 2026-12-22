# ----------------------------------------------------------------------
# ObjectUplinks
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from dataclasses import dataclass


@dataclass(frozen=True)
class ObjectUplinks:
    object_id: int
    uplinks: list[int]
    rca_neighbors: list[int]
