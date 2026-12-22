# ---------------------------------------------------------------------
# XcvrPortType
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from enum import Enum


class XcvrPortType(Enum):
    """
    Transceiver port type.

    Attributes:
        LC: LC.
        LC_BIDI: LC bidirection (single-fiber).
        SC: SC.
        SC_BIDI: SC bidirection (single-fiber).
        RJ45: RJ45.
        OTHER: Other Type.
    """

    LC = "lc"
    LC_BIDI = "lc_bidi"
    SC = "sc"
    SC_BIDI = "sc_bidi"
    RJ45 = "rj45"
    OTHER = "other"

    def glyph_css_class(self) -> str | None:
        """Get glpyh class."""
        match self:
            case XcvrPortType.LC:
                return "gf lc-duplex-o"
            case XcvrPortType.LC_BIDI:
                return "gf lc-simplex-o"
            case XcvrPortType.SC:
                return "gf sc-duplex-o"
            case XcvrPortType.SC_BIDI:
                return "gf sc-simplex-o"
            case XcvrPortType.RJ45:
                return "gf ethernet-s"
            case XcvrPortType.OTHER:
                return None
