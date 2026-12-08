# ---------------------------------------------------------------------
# ISyncPrefixLists interface
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# NOC Modules
# NOC modules

# Python modules
from typing import Any, Required, TypedDict

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import (
    BooleanParameter,
    DictParameter,
    IPv4PrefixParameter,
    ListOfParameter,
    StringParameter,
)
from noc.core.profile.base import BaseProfile
from noc.core.script.base import BaseScript


class SyncPrefixListsItem(TypedDict):
    """Prefix-list sync result for a single list.

    Attributes:
        name: prefix-list name
        status: list was synced successfully
    """

    name: Required[str]
    status: Required[bool]


class ISyncPrefixLists(BaseInterface):
    """Prefix-list synchronization."""

    changed_prefix_lists = ListOfParameter(
        element=DictParameter(
            attrs={
                "name": StringParameter(),
                "prefix_list": ListOfParameter(element=IPv4PrefixParameter()),
                "strict": BooleanParameter(),
            }
        )
    )
    returns = list[SyncPrefixListsItem]


class BaseSyncPrefixLists[Q: BaseProfile = BaseProfile](BaseScript[list[SyncPrefixListsItem], Q]):
    """Sync (apply) prefix-lists on the device.

    Result is a list of prefix-lists with their sync status.
    """

    def execute(
        self, *, changed_prefix_lists: list[Any], **kwargs: Any
    ) -> list[SyncPrefixListsItem]:
        return super().execute(changed_prefix_lists=changed_prefix_lists, **kwargs)

    interface = ISyncPrefixLists
