# ---------------------------------------------------------------------
# MACRange
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from collections.abc import Iterable
from typing import Self

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import StringField

# NOC modules
from noc.core.mac import MAC


class MACRange(EmbeddedDocument):
    meta = {"strict": False, "auto_create_index": False}
    first_mac = StringField()
    last_mac = StringField()

    def __str__(self) -> str:
        if self.first_mac == self.last_mac:
            return str(self.first_mac)
        return f"{self.first_mac} - {self.last_mac}"

    @classmethod
    def from_str(cls: type[Self], first: str, last: str) -> Self:
        """
        Create MACRange from two macs.

        Rearrange when necessary.

        Args:
            first: First MAC.
            last: Last MAC.

        Returns:
            New MACRange instance.
        """
        if first > last:
            first, last = last, first
        return cls(first_mac=str(MAC(first)), last_mac=str(MAC(last)))

    def iter_as_int(self) -> Iterable[int]:
        """Iterate all MACs in range as integers."""
        return range(int(MAC(self.first_mac)), int(MAC(self.last_mac)) + 1)
