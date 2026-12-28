# ----------------------------------------------------------------------
# ProtocolVariant
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

# NOC modules
from noc.core.discriminator import (
    LambdaDiscriminator,
    OduDiscriminator,
    VlanDiscriminator,
    discriminator,
)

from .protocol_consts import PROTOCOL_DIRECTION_CODES, rx_mode

if TYPE_CHECKING:
    from ..protocol import Protocol


@dataclass(frozen=True)
class ProtocolVariant:
    """
    Add __contains__ for connection check
    """

    protocol: Protocol
    direction: str = "*"
    discriminator: str | None = None
    data: dict[str, str] | None = None
    modes: list[str] | None = None

    def __str__(self) -> str:
        return self.code

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ProtocolVariant):
            return NotImplemented
        r = self.protocol.id == other.protocol.id and self.direction == other.direction
        if not self.discriminator:
            return r
        return r and self.discriminator == other.discriminator

    def __contains__(self, item: ProtocolVariant) -> bool:
        if self.protocol.id != item.protocol.id or self.direction != item.direction:
            return False
        if (self.discriminator and not item.discriminator) or (
            not self.discriminator and item.discriminator
        ):
            return False
        return self.discriminator == item.discriminator

    def __hash__(self) -> int:
        return hash(self.code)

    @property
    def code(self) -> str:
        if not self.discriminator and self.direction == "*":
            return self.protocol.code
        if not self.discriminator:
            return f"{self.direction}{self.protocol.code}"
        return f"{self.direction}::{self.protocol.code}::{self.discriminator}"

    @classmethod
    def get_by_code(cls: type[Self], code: str) -> Self:
        """
        Generate Protocol Variant by code
        LLDP -> LLDP
        >LLDP > LLDP, >
        >::LLDP > LLDP, >
        """
        from ..protocol import Protocol

        # d_code, *x = code.split("::")
        # vd_code = None  # Variant Discriminator Code
        if code[0] in PROTOCOL_DIRECTION_CODES:
            d_code, p_code = code[0], code[1:]
        else:
            d_code, p_code = "*", code
        # Split modes
        match = rx_mode.match(p_code)
        if match:
            p_code, m = match.groups()
            modes = [x.strip() for x in m.split(",")]
        else:
            modes = None
        p_code, *vd_code = p_code.strip(":").split("::")
        # Detect Protocol Code
        if len(vd_code) > 1:
            msg = f"Unknown variant format: {code}"
            raise ValueError(msg)
        if vd_code:
            vd_code = vd_code[0]
        protocol = Protocol.get_by_code(p_code)
        if not protocol and "-" in p_code:
            # Old format
            p_code, vd_code = p_code.rsplit("-", 1)
            protocol = Protocol.get_by_code(p_code)
        if not protocol:
            msg = f"Unknown protocol code: {p_code}"
            raise ValueError(msg)
        return cls(protocol, d_code, vd_code, modes=modes)

    def get_discriminator(
        self,
    ) -> LambdaDiscriminator | OduDiscriminator | VlanDiscriminator | None:
        if not self.protocol.discriminator:
            return None
        if self.protocol.discriminator != "loader":
            return discriminator(
                f"{self.protocol.discriminator}::{self.discriminator or self.protocol.discriminator_default}"
            )
        ds = self.protocol.get_discriminator_source(self.data)
        if ds is None:
            return None
        return ds.get_discriminator_instance(self.discriminator)
