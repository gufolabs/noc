# ----------------------------------------------------------------------
# Result
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
from pydantic import BaseModel


class Result(BaseModel):
    id: str | None = None
    status: bool = True
    error: str | None = None
    error_code: str | None = None
    error_fields: list[str] | None = None
