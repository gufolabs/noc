# ----------------------------------------------------------------------
# Interface behavior tests: examples per script interface
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
Behavior tests for every script interface with a returns contract.

For each interface three auto-generated examples are run through
`script_clean_result`:

- canonical: a full example must reach a stable fixed point
  (cleaning again changes nothing)
- minimal: only required fields must be accepted
- bad: a required field dropped must be rejected

In addition, hand-written realistic payloads verify actual
normalization values for the most important interfaces.
"""

# Python modules
import importlib
import pathlib

# Third-party modules
import pytest

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceTypeError


class _Profile:
    """Minimal fake profile (identity interface name conversion)"""

    def convert_interface_name(self, name):
        return name


PROFILE = _Profile()

# NOC modules
from noc.sa.interfaces import igetarp, igetchassisid, igetconfig, igetversion

from .samples import drop_required, minimal, sample


def _modules():
    old_dir = pathlib.Path(__file__).parent / "old"
    return sorted(p.stem for p in old_dir.glob("i*.py"))


def _get_cls(mod):
    m = importlib.import_module(f"noc.sa.interfaces.{mod}")
    for v in vars(m).values():
        if isinstance(v, type) and issubclass(v, BaseInterface) and v.__name__.startswith("I"):
            if getattr(v, "returns", None) is not None:
                return v
    pytest.skip(f"{mod} has no returns")


@pytest.mark.parametrize("mod", _modules())
def test_canonical_example(mod):
    """A full example must clean to a stable fixed point"""
    cls = _get_cls(mod)
    p = cls.returns
    full = sample(p)
    out = p.script_clean_result(PROFILE, full)
    assert out == p.script_clean_result(PROFILE, out), f"{mod}: not idempotent"


@pytest.mark.parametrize("mod", _modules())
def test_minimal_example(mod):
    """Only required fields must be accepted"""
    cls = _get_cls(mod)
    p = cls.returns
    m = minimal(p)
    p.script_clean_result(PROFILE, m)  # must not raise


@pytest.mark.parametrize("mod", _modules())
def test_bad_example(mod):
    """A required field dropped must be rejected"""
    cls = _get_cls(mod)
    p = cls.returns
    bad = drop_required(p)
    if bad is None:
        pytest.skip(f"{mod}: no droppable required field")
    with pytest.raises(InterfaceTypeError):
        p.script_clean_result(PROFILE, bad)


def test_igetcversion_example():
    data = {
        "vendor": "Cisco",
        "platform": "ios",
        "version": "15.2(7)E4",
        "image": "c2800-advipsk9-mz.152-7.E4.bin",
        "attributes": {"arch": "IOS"},
    }
    assert igetversion.IGetVersion().clean_result(data) == data


def test_igetcversion_example_missing_required():
    with pytest.raises(InterfaceTypeError):
        igetversion.IGetVersion().clean_result({"vendor": "Cisco"})


def test_igetarp_example():
    data = [
        {"ip": "10.0.0.1", "mac": "00:11:22:33:44:55", "interface": "Gi 1/0/1"},
        {"ip": "10.0.0.2", "mac": "AA:BB:CC:DD:EE:FF", "interface": "Gi 1/0/2"},
    ]
    assert igetarp.IGetARP().clean_result(data) == data


def test_igetcconfig_example_string():
    result = igetconfig.IGetConfig().clean_result("hostname r1\n")
    assert result == "hostname r1\n"


def test_igetcconfig_example_named():
    data = [{"name": "running", "config": "hostname r1\n"}, {"name": "startup", "config": ""}]
    assert igetconfig.IGetConfig().clean_result(data) == data


def test_igetchassisid_example_mac_hex():
    """MAC without separators is normalized to colon form"""
    data = [{"first_chassis_mac": "001122334455", "last_chassis_mac": "001122334456"}]
    result = igetchassisid.IGetChassisID().clean_result(data)
    assert result == [
        {"first_chassis_mac": "00:11:22:33:44:55", "last_chassis_mac": "00:11:22:33:44:56"}
    ]
