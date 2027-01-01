# ---------------------------------------------------------------------
# noc.adapters.nag__snr_enos.get_inventory tests
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from types import SimpleNamespace
from typing import Any

# NOC modules
from noc.adapters.nag__snr_enos.get_inventory import Script

SHOW_SLOT_OUTPUT = (
    "Software package version : 1.0.0\n"
    "Bootrom version : 2.0\n"
    "CPLD version : 3\n"
    "Hardware version : HW-1\n"
    "Serial number : SN-1\n"
    "Manufacture date : 2020/01/01\n"
)


def make_script(is_foxgate_cli: bool, show_slot: str = SHOW_SLOT_OUTPUT) -> Script:
    s = object.__new__(Script)
    s.is_foxgate_cli = is_foxgate_cli  # ty: ignore[missing-attribute] -- matcher attr
    s.capabilities = {
        "Chassis | Serial Number": "CHASSIS-SN",
        "Chassis | HW Version": "CHASSIS-HW",
    }
    s.scripts = SimpleNamespace(get_version=lambda: {"platform": "SNR", "vendor": "NAG"})  # ty: ignore[invalid-assignment] -- mock
    s.cli = lambda cmd, **_: show_slot  # ty: ignore[invalid-assignment] -- mock
    s.get_transceivers = lambda slot_id: []
    return s


def test_non_foxgate_builds_chassis_from_show_slot() -> None:
    """Non-foxgate path must parse `show slot` and build per-slot CHASSIS records."""
    s = make_script(is_foxgate_cli=False)
    r = s.execute_cli()
    assert len(r) == 1
    assert r[0]["type"] == "CHASSIS"
    assert r[0]["number"] == "1"
    assert r[0]["vendor"] == "NAG"
    assert r[0]["part_no"] == ["SNR"]
    assert r[0]["revision"] == "HW-1"
    assert r[0]["serial"] == "SN-1"
    assert r[0]["mfg_date"] == "2020-01-01"


def test_non_foxgate_fallback_when_show_slot_fails() -> None:
    """When `show slot` yields no match, fall back to a single CHASSIS from capabilities."""
    s = make_script(is_foxgate_cli=False, show_slot="unsupported command\n")
    r = s.execute_cli()
    assert len(r) == 1
    assert r[0]["type"] == "CHASSIS"
    assert "number" not in r[0]
    assert r[0]["revision"] == "CHASSIS-HW"
    assert r[0]["serial"] == "CHASSIS-SN"


def test_foxgate_returns_early_without_show_slot() -> None:
    """Foxgate path returns a single CHASSIS record and must not query `show slot`."""
    s = make_script(is_foxgate_cli=False)
    s.is_foxgate_cli = True  # ty: ignore[missing-attribute] -- matcher attr
    called: list[str] = []

    def cli(cmd: str, **kwargs: Any) -> str:
        called.append(cmd)
        return SHOW_SLOT_OUTPUT

    s.cli = cli  # ty: ignore[invalid-assignment] -- mock
    r = s.execute_cli()
    assert len(r) == 1
    assert r[0]["type"] == "CHASSIS"
    assert "number" not in r[0]
    assert r[0]["revision"] == "CHASSIS-HW"
    assert r[0]["serial"] == "CHASSIS-SN"
    assert "show slot" not in called
