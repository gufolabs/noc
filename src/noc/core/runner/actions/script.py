# ---------------------------------------------------------------------
# script action
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import asyncio

# NOC modules
from noc.models.managedobject import ManagedObject

from .base import ActionError, BaseAction


class ScriptAction(BaseAction):
    """
    Run script
    """

    name = "script"

    # ty: ignore[incompatible-method-override]  # required inputs enforced by job validation
    async def execute(
        self,
        *,
        script: str,
        managed_object: int,
        dry_run: bool = False,
        **kwargs: str,
    ) -> None:
        if dry_run or not managed_object:
            self.logger.info(
                "[Dry run] managed_object=%s script=%s args=%s", managed_object, script, kwargs
            )
            return
        # Resolve Managed Object
        mo = await asyncio.to_thread(ManagedObject.get_by_id, managed_object)
        if not mo:
            self.logger.info("Cannot find managed object: %s", managed_object)
            msg = "Cannot find managed object"
            raise ActionError(msg)
        # Run script
        self.logger.info("Run managed_object=%s script=%s args=%s", managed_object, script, kwargs)
        # @todo: Wrap and catch errors
        scr = mo.scripts[script]
        await asyncio.to_thread(scr, **kwargs)
        return
