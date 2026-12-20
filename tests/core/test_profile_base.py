# ----------------------------------------------------------------------
# noc.core.profile.base unittests
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Third-party modules
import pytest

# NOC modules
from noc.core.profile.base import BaseProfile


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("192.168.2.0/24", "192.168.2.0/24"),
        ("192.168.2.0 255.255.255.0", "192.168.2.0 255.255.255.0"),
    ],
)
def test_convert_prefix(value: str, expected: str) -> None:
    assert BaseProfile().convert_prefix(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("00:11:22:33:44:55", "00:11:22:33:44:55"),
    ],
)
def test_convert_mac_to_colon(value: str, expected: str) -> None:
    assert BaseProfile().convert_mac_to_colon(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("00:11:22:33:44:55", "0011.2233.4455"),
    ],
)
def test_convert_mac_to_cisco(value: str, expected: str) -> None:
    assert BaseProfile().convert_mac_to_cisco(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("00:11:22:33:44:55", "0011-2233-4455"),
    ],
)
def test_convert_mac_to_huawei(value: str, expected: str) -> None:
    assert BaseProfile().convert_mac_to_huawei(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("00:11:22:33:44:55", "00-11-22-33-44-55"),
    ],
)
def test_convert_mac_to_dashed(value: str, expected: str) -> None:
    assert BaseProfile().convert_mac_to_dashed(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Gi0", "Gi 0"),
        ("GigabitEthernet0", "Gi 0"),
        ("Gi 0", "Gi 0"),
        ("tengigabitethernet 1/0/1", "Te 1/0/1"),
        ("tengigabitethernet 1/0/1.5", "Te 1/0/1.5"),
        ("Se 0/1/0:0", "Se 0/1/0:0"),
        ("Se 0/1/0:0.10", "Se 0/1/0:0.10"),
        ("ATM1/1/ima0", "At 1/1/ima0"),
        ("Port-channel5B", "Po 5B"),
    ],
)
def test_convert_interface_name_cisco(value: str, expected: str) -> None:
    assert BaseProfile().convert_interface_name_cisco(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Gi 0/1", "Gi 0/1"),
        ("Gi 0/1.15", "Gi 0/1"),
    ],
)
def test_root_interface(value: str, expected: str) -> None:
    assert BaseProfile().root_interface(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Gi 4/15", 4),
        ("Lo", None),
        ("ge-1/1/0", 1),
    ],
)
def test_get_linecard(value: str, expected: int | None) -> None:
    assert BaseProfile().get_linecard(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Gi 1/4/15", 1),
        ("Lo", None),
        ("Te 2/0/1.5", 2),
        ("Se 0/1/0:0.10", 0),
        ("3:2", 3),
        ("3/2", 3),
    ],
)
def test_get_stack_number(value: str, expected: int | None) -> None:
    assert BaseProfile().get_stack_number(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Gi 1/4/15", "4/15"),
        ("Lo", "Lo"),
        ("Te 2/0/1.5", "0/1"),
        ("Se 0/1/0:0.10", "0"),
        ("3:2", "2"),
        ("3/2", "3/2"),
        ("GigabitEthernet X/0/1", "0/1"),
        ("GigabitEthernet1_sfp", "1"),
        ("Gi1_sfp", "1"),
        ("sfp 9", "9"),
    ],
)
def test_get_connection_path(value: str, expected: str) -> None:
    assert BaseProfile().get_connection_path(value) == expected
