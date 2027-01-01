# ---------------------------------------------------------------------
# Prefix-list-optimizing tree
#
# Tree is a binary tree containing prefixes.
# Each prefix is represented as sequence of the bits.
# All prefixes start with root.
# Zero bit on apropriative position in prefix means
# the prefix will be directed left from current node.
# The set bit means right direction.
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.ip import IP, IPv4

__all__ = ["optimize_prefix_list", "optimize_prefix_list_maxlen"]


class Node:
    """
    Optimizing prefix tree.
    """

    __slots__ = ["children", "is_final", "n", "parent", "prefix"]

    def __init__(self, parent=None, prefix=None, prefixes=None) -> None:
        self.parent = parent
        self.prefix = prefix or []
        self.children = [None, None]
        self.is_final = False
        self.n = 0
        if prefixes:
            for p in prefixes:
                self.append_prefix(p)

    def append_binary_prefix(self, prefix) -> None:
        """
        Append binary prefix to a tree.
        Binary prefix is a list of integers
        """
        lp = len(prefix)
        self.n = max(lp, self.n)
        if not prefix:
            # Optimization #1
            # Remove existing specifics
            # When summary accepted
            if not self.is_final:
                self.release_children()
                # Mark this node as final
                self.is_final = True
            return
        # Optimization #2
        # Do not append specifics when summary exists
        if self.is_final:
            return
        d = prefix.pop(0)
        # Optimization #3
        # Do not append child when another final child exists.
        # Make this node final instead (summarize two prefixes)
        if not prefix:
            c = self.children[(d + 1) % 2]  # Other children
            if c is not None and c.is_final:
                self.release_children()
                # Optimization #4
                # When summarized prefixes try to summarize
                # with siblings
                n = self.parent
                while n:
                    c0, c1 = n.children
                    if c0 and c1 and c0.is_final and c1.is_final:
                        n.release_children()
                        n = n.parent
                    else:
                        break
                return
        # Cannot reduce prefix (yet). Append to the tree
        if not self.children[d]:
            self.children[d] = Node(self, [*self.prefix, d])
        self.children[d].append_binary_prefix(prefix)

    def append_prefix(self, prefix) -> None:
        self.append_binary_prefix(list(IP.prefix(prefix).iter_bits()))

    def get_prefixes(self):
        """
        Fetch all remaining prefixes as a list
        """
        if self.is_final:
            return [IPv4.from_bits(self.prefix).prefix_str]
        r = []
        for c in self.children:
            if c is not None:
                r += c.get_prefixes()
        return r

    def get_prefixes_maxlen(self):
        """
        Extract remaining prefixes as a list of (prefix, maxlen)
        """
        if self.is_final:
            return [(IPv4.from_bits(self.prefix), self.n + len(self.prefix))]
        r = []
        for c in self.children:
            if c is not None:
                r += c.get_prefixes_maxlen()
        return r

    def release(self) -> None:
        """
        Drop current node from tree
        """
        self.parent = None
        self.release_children()

    def release_children(self) -> None:
        """
        Drop all children and mark node as final
        """
        [c.release() for c in self.children if c is not None]
        self.children = [None, None]
        self.is_final = True


def optimize_prefix_list(prefix_list):
    """Optimize prefix list.

    Accepts a list of prefixes and returns a reduced list that covers the
    same address space.

    Examples:
        ["192.168.128.0/24", "192.168.0.0/16"] -> ["192.168.0.0/16"]
        ["192.168.0.0/24", "192.168.1.0/24"] -> ["192.168.0.0/23"]
        ["192.168.{i}.0/24" for i in range(16)] -> ["192.168.0.0/20"]
        ["192.168.0.0/24", "192.168.0.0/24"] -> ["192.168.0.0/24"]

    Args:
        prefix_list: List of IPv4 prefixes in dotted notation.

    Returns:
        Reduced list of prefixes.
    """
    return Node(prefixes=prefix_list).get_prefixes()


def optimize_prefix_list_maxlen(prefix_list):
    """Optimize prefix list keeping the maximum prefix length.

    Accepts a list of prefixes and returns a reduced list of
    ``(prefix, maxlen)`` tuples that covers the same address space.

    Examples:
        ["192.168.128.0/24", "192.168.0.0/16"] -> [(192.168.0.0/16, 24)]
        ["192.168.0.0/24", "192.168.1.0/24"] -> [(192.168.0.0/23, 24)]
        ["192.168.{i}.0/24" for i in range(17)] ->
            [(192.168.0.0/20, 24), (192.168.16.0/24, 24)]

    Args:
        prefix_list: List of IPv4 prefixes in dotted notation.

    Returns:
        Reduced list of ``(IPv4, maxlen)`` tuples.
    """
    return Node(prefixes=prefix_list).get_prefixes_maxlen()
