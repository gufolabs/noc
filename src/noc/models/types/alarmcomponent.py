# ---------------------------------------------------------------------
# AlarmComponent
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import (
    Generic,
    Protocol,
    runtime_checkable,
)


@runtime_checkable
class AlarmComponent(Protocol):
    def get_component(self, **kwargs) -> Generic | None: ...
