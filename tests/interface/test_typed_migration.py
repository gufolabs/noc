# ----------------------------------------------------------------------
# Migration identity test: old Parameter DSL vs typed contract
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

"""
For every interface module, compares the runtime Parameter tree built from
the original Parameter DSL (kept in tests/interface/old/) against the one
lowered from the typed contract (noc.sa.interfaces.*).

Builds canonical, minimal and bad fixtures from the old tree and asserts:

- script_clean_result outputs are identical (canonical + minimal)
- both trees reject the bad fixture
"""

# Python modules
import importlib
import pathlib

# Third-party modules
import pytest

# NOC modules
from noc.core.interface.base import BaseInterface
from noc.core.interface.parameter import InterfaceTypeError

from .samples import OLD_PKG, drop_required, minimal, sample


def _interface_classes(mod):
    for v in vars(mod).values():
        if (
            isinstance(v, type)
            and issubclass(v, BaseInterface)
            and v.__module__ == mod.__name__
            and v.__name__.startswith("I")
        ):
            yield v


def _modules():
    old_dir = pathlib.Path(__file__).parent / "old"
    return sorted(p.stem for p in old_dir.glob("i*.py"))


def _get_cls(mod):
    cls = next(_interface_classes(mod))
    if not hasattr(cls, "returns") or cls.returns is None:
        pytest.skip(f"{mod} has no returns")
    return cls


class _Profile:
    """Minimal fake profile (identity interface name conversion)"""

    def convert_interface_name(self, name):
        return name


PROFILE = _Profile()


@pytest.mark.parametrize("mod", _modules())
def test_migration_identity(mod):
    new_mod = importlib.import_module(f"noc.sa.interfaces.{mod}")
    old_mod = importlib.import_module(f"{OLD_PKG}.{mod}")
    new_cls = _get_cls(new_mod)
    old_cls = _get_cls(old_mod)
    old_p, new_p = old_cls.returns, new_cls.returns

    full = sample(old_p)
    assert old_p.script_clean_result(PROFILE, full) == new_p.script_clean_result(PROFILE, full), (
        f"{mod}: canonical fixture mismatch"
    )

    m = minimal(old_p)
    assert old_p.script_clean_result(PROFILE, m) == new_p.script_clean_result(PROFILE, m), (
        f"{mod}: minimal fixture mismatch"
    )

    bad = drop_required(old_p)
    if bad is not None:
        with pytest.raises(InterfaceTypeError):
            old_p.script_clean_result(PROFILE, bad)
        with pytest.raises(InterfaceTypeError):
            new_p.script_clean_result(PROFILE, bad)
