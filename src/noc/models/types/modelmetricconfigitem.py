# ----------------------------------------------------------------------
# ModelMetricConfigItem
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel


class ModelMetricConfigItem(BaseModel):
    metric_type: str
    is_stored: bool = True
    interval: int | None = 0

    def __str__(self) -> str:
        return self.metric_type
