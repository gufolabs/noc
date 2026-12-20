# ---------------------------------------------------------------------
# inv.inv metric plugin
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------
# Python modules
import datetime as dt
import operator
from typing import Any

# Third-party modules
import orjson
from django.http import HttpRequest

# NOC modules
from noc.core.clickhouse.connect import connection
from noc.core.i18n import t
from noc.inv.models.sensor import Sensor

from .base import InvPlugin


class MetricPlugin(InvPlugin):
    name = "metric"
    js = "NOC.inv.inv.plugins.metric.MetricPanel"

    def get_sensor_values(self) -> dict[int, float]:
        r = {}
        ch = connection()
        now = dt.datetime.now().replace(microsecond=0)
        query = ch.execute(
            """
            SELECT sensor, argMax(value, ts) AS v
            FROM sensor
            WHERE date >= %s
            GROUP BY sensor
            FORMAT JSONEachRow
            """,
            return_raw=True,
            args=[now.date().isoformat()],
        )
        for d in query.splitlines():
            d = orjson.loads(d)
            r[int(d["sensor"])] = float(d["v"])
        return r

    def get_position(self, value, p_start, p_end, a_start, a_end) -> float:
        """
        Getting relative value position, by formula x = a + ((b - a) * c / 100)
        """
        relative_value = value / (a_end - a_start) * 100
        return round(p_start + ((p_end - p_start) * relative_value) / 100, 2)

    def get_threshold_ranges(
        self, thresholds, value
    ) -> tuple[int | None, int | None, float, list[dict[str, Any]]]:
        """
        Getting Thresholds Value Ranges, Caclculate if value has settings thresholds
        "left": 50,
        "right": 120,
        "color": "#d2403d",
        #d2403d - critical
        #fce97d - warning
        """
        if value is None:
            return None, None, 50, []
        r = []
        left = sorted([t for t in thresholds if t["op"] == "<="], key=operator.itemgetter("value"))
        right = sorted([t for t in thresholds if t["op"] == ">="], key=operator.itemgetter("value"))
        min_value = min(value, left[0]["value"] if left else value) - 10
        max_value = max(value, right[-1]["value"] if right else value) + 10
        if len(left) == 1:
            left[0]["relative_position"] = 10
            r.append(
                {
                    "left": min_value,
                    "right": left[0]["value"],
                    "relative_position": {
                        "left": 0,
                        "right": 10,
                    },
                    "color": "#d2403d",
                }
            )
        elif len(left) > 1:
            left[0]["relative_position"] = 10
            left[-1]["relative_position"] = 30
            r += [
                {
                    "left": min_value,
                    "right": left[0]["value"],
                    "relative_position": {
                        "left": 0,
                        "right": 10,
                    },
                    "color": "#d2403d",
                },
                {
                    "left": left[0]["value"],
                    "right": left[-1]["value"],
                    "relative_position": {
                        "left": 10,
                        "right": 30,
                    },
                    "color": "#fce97d",
                },
            ]
        if len(right) == 1:
            right[0]["relative_position"] = 90
            r.append(
                {
                    "left": right[0]["value"],
                    "right": max_value,
                    "relative_position": {
                        "left": 90,
                        "right": 100,
                    },
                    "color": "#d2403d",
                }
            )
        elif len(right) > 1:
            right[0]["relative_position"] = 70
            right[-1]["relative_position"] = 90
            r += [
                {
                    "left": right[0]["value"],
                    "right": right[-1]["value"],
                    "relative_position": {
                        "left": 70,
                        "right": 90,
                    },
                    "color": "#fce97d",
                },
                {
                    "left": right[-1]["value"],
                    "right": max_value,
                    "relative_position": {
                        "left": 90,
                        "right": 100,
                    },
                    "color": "#d2403d",
                },
            ]
        # Calculate relative value
        absolute_start, absolute_end = min_value, max_value  # Absolute_start, Absolute end
        relative_start, relative_end = 0, 100
        for num, x in enumerate(r, start=1):
            if num == 1 and value < x["left"]:
                relative_end = x["relative_position"]["right"]
                absolute_end = x["left"]["right"]
                break
            if x["left"] < value < x["right"]:
                relative_start, relative_end = (
                    x["relative_position"]["left"],
                    x["relative_position"]["right"],
                )
                absolute_start, absolute_end = x["left"], x["right"]
                break
            if len(r) == num and value > x["right"]:
                relative_start = x["relative_position"]["left"]
                absolute_start = x["left"]
                break
        return (
            min_value,
            max_value,
            self.get_position(value, relative_start, relative_end, absolute_start, absolute_end),
            r,
        )

    def get_data(self, request: HttpRequest, o):
        """
        Getting Object sensors
        """
        r = []
        values = self.get_sensor_values()
        print(values)
        for s in Sensor.objects.filter(object__in=[o.id, *o.iter_children()]):
            components = list(s.labels)
            if s.object != o:
                components.insert(0, f"object::{o.name}")
            value = values.get(s.bi_id)
            min_value, max_value, position, ranges = self.get_threshold_ranges([], value)
            r.append(
                {
                    "bi_id": str(s.bi_id),
                    "id": str(s.id),
                    "object": str(o.id),
                    "object__label": o.name,
                    "name": str(s.local_id),
                    "component": ",".join(components),
                    "component__label": " ".join(components),
                    "units": str(s.units.id),
                    "units__label": s.units.name,
                    "value": value,
                    "min_value": min_value,
                    "max_value": max_value,
                    "relative_position": position,
                    "oper_state": "ok",
                    "oper_state__label": t("status-ok"),
                    # "description": s.description,
                    "ranges": ranges,
                }
            )
        return r

    def init_plugin(self) -> None:
        super().init_plugin()
