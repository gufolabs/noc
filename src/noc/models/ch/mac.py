# ----------------------------------------------------------------------
# MAC Model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from collections import defaultdict
from collections.abc import Iterator
from typing import Any

# NOC modules
from noc.config import config
from noc.core.bi.dictionaries.interfaceprofile import InterfaceProfile
from noc.core.bi.dictionaries.managedobject import ManagedObject
from noc.core.bi.dictionaries.networksegment import NetworkSegment
from noc.core.clickhouse.engines import MergeTree
from noc.core.clickhouse.fields import (
    DateField,
    DateTimeField,
    ReferenceField,
    StringField,
    UInt8Field,
    UInt16Field,
    UInt64Field,
)
from noc.core.clickhouse.model import Model


class MAC(Model):
    """
    MAC address table snapshot

    Common queries:

    Last seen MAC location:

    SELECT timestamp, object, interface
    FROM mac
    WHERE
      date >= ?
      AND mac = ?
       AND uni = 1
    ORDER BY timestamp DESC LIMIT 1;

    All MAC locations for date interval:

    SELECT timestamp, object, interface
    FROM mac
    WHERE
      date >= ?
      AND mac = ?
      AND uni = 1;

    Attributes:
        date: Date
        ts: Created
        managed_object: Object Name
        mac: MAC
        interface: Interface
        interface_profile: Interface Profile
        segment: Network Segment
        vlan: VLAN
        is_uni: Is UNI
        from_event: Row deployed from event
    """

    class Meta:
        db_table = "mac"
        engine = MergeTree(
            "date", ("date", "managed_object"), primary_keys=("date", "managed_object")
        )

    date = DateField()
    ts = DateTimeField()
    managed_object = ReferenceField(ManagedObject)
    mac = UInt64Field()
    interface = StringField()
    interface_profile = ReferenceField(InterfaceProfile)
    segment = ReferenceField(NetworkSegment)
    vlan = UInt16Field()
    is_uni = UInt8Field()
    from_event = UInt8Field()

    def mac_filter(
        self, query: dict[str, Any], offset: int = 0, limit: int = 400, convert_mac: bool = False
    ) -> Iterator[dict[str, Any]]:
        """
        Filter interface to MACDB
        Args:
            query: Query to MACDB
            offset: Offset output data
            limit: limit data count
            convert_mac: Conver MAC from int to str represent
        select max(ts), managed_object, interface, vlan from mac
        where like(MACNumToString(mac), 'A0:AB:1B%') group by managed_object, interface, vlan;
        """
        query_field = ["mac", "managed_object"]
        t0 = dt.datetime.now() - dt.timedelta(seconds=config.web.macdb_window)
        t0 = t0.replace(microsecond=0)

        if not query:
            return

        f_filter = {
            "$and": [
                {"$gte": [{"$field": "date"}, t0.date().isoformat()]},
                {"$gte": [{"$field": "ts"}, t0.isoformat(sep=" ")]},
            ]
        }
        for k in query:
            field = k
            q = "eq"
            if "__" in field:
                field, q = k.split("__")
            if field not in query_field:
                # Not implemented
                continue
            if q == "like" and not convert_mac:
                field = "MACNumToString(mac)"
            # @todo convert mac all
            if isinstance(query[k], list) and len(query[k]) == 1:
                arg = query[k][0]
            else:
                arg = query[k]
            if isinstance(arg, str):
                arg = arg.strip()
            f_filter["$and"].append({f"${q}": [{"$field": field}, arg]})
        if not f_filter:
            return
        fields = [
            {"expr": "argMax(ts, ts)", "alias": "timestamp", "order": 0},
            {"expr": "mac", "alias": "mac", "group": 1},
            {"expr": "vlan", "alias": "vlan", "group": 2},
            {"expr": "managed_object", "alias": "managed_object", "group": 3},
            {"expr": "argMax(interface, ts)", "alias": "interface"},
        ]
        if convert_mac:
            fields[1]["expr"] = "MACNumToString(mac)"
        # @todo paging (offset and limit)
        # @todo check in list
        ch_query = {"fields": fields, "filter": f_filter, "limit": limit}
        if offset:
            ch_query["offset"] = offset
        res = self.query(ch_query)
        # print res
        for r in res["result"]:
            yield dict(zip(res["fields"], r))

    def get_neighbors_by_mac(self, macs, mos=None):
        """
        Return list BI ID MO by interfaces. Filter mo by macs
        Args:
            macs: list(int)
            mos: list(int)
        Returns:
            Dict {mo_a: {iface1: [mo1, mo2], iface2: [mo3, mo4], ...}, mo_b: ...}
        """
        if not macs and not mos:
            return None
        neighbors = defaultdict(dict)
        if mos:
            query = {"managed_object__in": mos}
        else:
            query = {"mac__in": macs}
        for r in self.mac_filter(query):
            agg = int(r["managed_object"])
            if r["interface"] in neighbors[agg]:
                neighbors[agg][r["interface"]].append(int(r["mac"]))
            else:
                neighbors[agg][r["interface"]] = [int(r["mac"])]

        return neighbors

    def get_mac_history(self, mac) -> list[Any]:
        return []
