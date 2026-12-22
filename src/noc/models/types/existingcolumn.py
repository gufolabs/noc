# ---------------------------------------------------------------------
# ExistingColumn
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from dataclasses import dataclass


@dataclass
class ExistingColumn:
    name: str
    type: str
    default_kind: str | None = None  # DEFAULT, MATERIALIZED
    default_expression: str | None = None
