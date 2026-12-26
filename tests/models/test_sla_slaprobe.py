# ----------------------------------------------------------------------
# SLAProbe tests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.models.slaprobe import SLAProbe


def test_get_target_without_target() -> None:
    # Null target must not raise (is_ipv4(None) would)
    probe = SLAProbe()
    assert probe.get_target() is None  # ty: ignore[missing-argument]
