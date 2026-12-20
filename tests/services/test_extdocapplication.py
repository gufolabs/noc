# ----------------------------------------------------------------------
# Test name-derived category tree helpers
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

# NOC modules
from noc.services.web.base.extdocapplication import (
    CATEGORY_SEPARATOR,
    CategoryTreeMixin,
    category_name,
    category_regex,
)


def matches(category: str, name: str) -> bool:
    return re.fullmatch(category_regex(category), name) is not None


def test_category_name() -> None:
    assert category_name("Network | LLDP | Vlan_Absent") == "Network | LLDP"
    assert category_name("Network | LLDP") == "Network"
    assert category_name("Network") == "Network"
    assert category_name(f"A{CATEGORY_SEPARATOR}B{CATEGORY_SEPARATOR}C{CATEGORY_SEPARATOR}D") == (
        f"A{CATEGORY_SEPARATOR}B{CATEGORY_SEPARATOR}C"
    )


def test_category_regex() -> None:
    # Exact match
    assert matches("Network | LLDP", "Network | LLDP")
    # Direct child
    assert matches("Network | LLDP", "Network | LLDP | Vlan_Absent")
    # Not a deeper descendant (direct category only)
    assert not matches("Network | LLDP", "Network | LLDP | A | B")
    assert not matches("Network", "Network | LLDP | A | B")
    # Not a sibling
    assert not matches("Network | LLDP", "Network | LLDP2")
    # Not a parent
    assert not matches("Network | LLDP", "Network")
    # Root category
    assert matches("Network", "Network")
    assert matches("Network", "Network | LLDP")
    assert not matches("Network", "NetworkX")
    # Special characters
    assert matches("C++ | X", "C++ | X")
    assert matches("C++ | X", "C++ | X | Y")
    assert not matches("C++ | X", "C+++ | X")


def test_get_category_nodes_root() -> None:
    names = [
        "Network",
        "Network | LLDP",
        "Network | LLDP | Vlan_Absent",
        "Network | VLAN",
        "xPON",
        "xPON | OLT",
    ]
    nodes = CategoryTreeMixin.get_category_nodes(names)
    assert nodes == [
        {"id": "Network", "label": "Network"},
        {"id": "xPON", "label": "xPON"},
    ]


def test_get_category_nodes_children() -> None:
    names = [
        "Network | LLDP",
        "Network | LLDP | Vlan_Absent",
        "Network | LLDP | Neighbors",
        "Network | VLAN",
        "xPON | OLT",
    ]
    nodes = CategoryTreeMixin.get_category_nodes(names, "Network")
    assert nodes == [
        {"id": "Network | LLDP", "label": "LLDP"},
        {"id": "Network | VLAN", "label": "VLAN"},
    ]
    # Deep level
    nodes = CategoryTreeMixin.get_category_nodes(names, "Network | LLDP")
    assert nodes == [
        {"id": "Network | LLDP | Neighbors", "label": "Neighbors"},
        {"id": "Network | LLDP | Vlan_Absent", "label": "Vlan_Absent"},
    ]
    # Unknown parent
    assert CategoryTreeMixin.get_category_nodes(names, "Nothing") == []
