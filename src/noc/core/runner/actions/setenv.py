# ---------------------------------------------------------------------
# setenv action
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

from .base import BaseAction


class SetEnvAction(BaseAction):
    """
    Set environment variable.
    """

    name = "setenv"

    # ty: ignore[incompatible-method-override]  # required inputs enforced by job validation
    async def execute(self, *, name: str, value: str, **kwargs: str) -> str:
        self.logger.info("Setting environment `%s` to `%s`", name, value)
        self.env[name] = value
        return value
