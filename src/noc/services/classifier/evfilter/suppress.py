# ----------------------------------------------------------------------
# SuppressFilter
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.fm.event import Event
from noc.core.hash import dict_hash_int, hash_int

from ..eventconfig import EventConfig
from .base import BaseEvFilter


class SuppressFilter(BaseEvFilter):
    """
    Event suppression filter. Filters out event basing on event suppress
    """

    update_deadline = True

    @staticmethod
    def event_hash(event: Event, event_config: EventConfig, e_vars) -> int:
        filters = event_config.filters
        suppress = filters.get("suppress") if filters is not None else None
        s_vars = suppress.vars if suppress else None
        ev_vars = event.vars or {}
        e_vars = {v: ev_vars.get(v, "") or "" for v in s_vars or []}
        var_hash = dict_hash_int(e_vars) if e_vars else 0
        return hash_int(f"{event.target.id}:{event_config.id}:{var_hash}")

    @staticmethod
    def get_window(event_config: EventConfig) -> int:
        if "suppress" not in event_config.filters:
            return 0
        return event_config.filters["suppress"].window
