# ----------------------------------------------------------------------
# VLAN tag manipulation engine
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from collections.abc import Sequence

VLAN = int
VLANRule = dict[str, str | int | None]


def process_vlan_map(vlans: list[VLAN], rules: Sequence[VLANRule]) -> list[VLAN]:
    """
    Apply VLAN translation rules for ethernet services.
    `vlans` are coded by list:
    * [] - untagged packet
    * [inner vlan] - 802.1Q
    * [outer vlan, inner vlan] - Q-in-Q
    By convention top of stack is first element.

    In additional to input vlan stack, internal vlan stack maintained.
    Internal stack populated by *pop* operations and
    can be popped by *push* and *swap* operations when *vlan* parameter is empty.

    Rules coded as dicts each with keys:
    * op - operation. One of:
      * pop -- Pop first tag and push to internal stack
      * push -- Push *vlan* parameter into vlan stack.
                If *vlan* parameter is empty - pop it from internal stack
      * swap - If *vlan* is not empty - push atop internal stack.
               Swap tops of vlan stack and of internal stack
      * drop - Drop top of internal stack
    * vlan - optional VLAN parameter

    Args:
        vlans: List of input vlan tags.
        rules: List of rules
    Returns:
        List of output vlan tags
    """
    result = vlans[:]
    stack = []
    for rule in rules:
        op = rule.get("op")
        if op == "pop":
            stack.insert(0, result.pop(0))
        elif op == "push":
            vlan = rule.get("vlan")
            if vlan is None:
                vlan = stack.pop(0)
            result.insert(0, vlan)
        elif op == "swap":
            vlan = rule.get("vlan")
            if vlan is None:
                vlan = stack.pop(0)
            v = result.pop(0)
            result.insert(0, vlan)
            stack.insert(0, v)
        elif op == "drop":
            stack.pop(0)
        elif op is None:
            msg = "Missed operation"
            raise ValueError(msg)
        else:
            msg = f"Invalid operation: {op}"
            raise ValueError(msg)
    return result


def process_chain(vlans: list[VLAN], chain: Sequence[Sequence[VLANRule]]) -> list[VLAN]:
    """
    Pass vlan stack through the chain of rules
    Args:
        vlans: Vlan stack as in process_vlan_map function
        chain: List of list of rules. i.e.  [first ingress, first egress, ..., last ingress, last egress]
    Returns:
        Vlan stack as in process_vlan_map function
    """
    result = vlans[:]
    for rules in chain:
        result = process_vlan_map(result, rules)
    return result
