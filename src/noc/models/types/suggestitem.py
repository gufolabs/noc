# ---------------------------------------------------------------------
# SuggestItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from dataclasses import dataclass

# NOC modules
from noc.core.script.scheme import CLICredential, Protocol, SNMPCredential


@dataclass(frozen=True)
class SuggestItem:
    """
    Attributes:
        credentials: List of suggests credentials
        labels: Match labels for rule
        protocols: List of allowed protocols
    """

    credentials: list[SNMPCredential | CLICredential]
    labels: list[frozenset[str]]
    protocols: tuple[Protocol, ...]

    def is_match(self, labels: set[str]) -> bool:
        if not self.labels:
            return True
        return bool(any(not set(ll) - labels for ll in self.labels))
