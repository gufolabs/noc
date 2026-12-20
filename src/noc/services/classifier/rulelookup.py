# ---------------------------------------------------------------------
# Rule lookup table
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import operator


class RuleLookup:
    def __init__(self, rules) -> None:
        self.rules = rules

    def lookup_rules(self, msg, vars):
        """Returns a list of events to lookup"""
        return self.rules

    def delete_rule(self, rid: str):
        """Remove Rules from Chain"""
        rules = []
        removed = None
        for r in self.rules:
            if r.id == rid:
                removed = r
                continue
            rules.append(r)
        if len(self.rules) != len(rules):
            self.rules = sorted(self.rules, key=operator.attrgetter("preference"))
        return removed

    def update_rule(self, rule):
        """Replace Rules on chain"""
        changed, rules = False, []
        for r in self.rules:
            if r.id == rule.id:
                rules.append(rule)
                changed |= True
                continue
            rules.append(r)
        if changed:
            self.rules = sorted(rules, key=operator.attrgetter("preference"))
        return changed

    def add_rule(self, rule) -> None:
        """Add Rule to Chain"""
        self.rules = sorted([*self.rules, rule], key=operator.attrgetter("preference"))
