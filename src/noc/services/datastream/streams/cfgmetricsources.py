# ----------------------------------------------------------------------
# cfgmetricsources datastream
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from typing import Any, Protocol, cast

# NOC modules
from noc.core.datastream.base import DataStream
from noc.models import get_model
from noc.models.managedobject import ManagedObject


class _MetricSource(Protocol):
    def has_configured_metrics(self) -> bool: ...

    def get_metric_config(self, source: Any) -> dict[str, Any]: ...


class CfgMetricSourcesDataStream(DataStream):
    name = "cfgmetricsources"

    @classmethod
    def get_object(cls, sid: str) -> dict[str, Any]:
        # Split source by model_id and bi_id
        source_type, sid = sid.split("::")
        sid = int(sid)
        model = get_model(source_type)
        if not model:
            msg = f"Unknown metric source: {source_type}"
            raise KeyError(msg)
        source = cast("_MetricSource", model.objects.filter(bi_id=sid).first())
        if not source:
            msg = f"Source {source_type} with id {sid} not found"
            raise KeyError(msg)
        if not source.has_configured_metrics:
            msg = "Not Configured metrics"
            raise KeyError(msg)
        config = source.get_metric_config(source)
        # Used bi_id as id
        config["id"] = str(sid)
        return config

    @classmethod
    def get_deleted_object(cls, sid):
        """
        Generate item for deleted object
        """
        if "::" in sid:
            _source_type, sid = sid.split("::")
        return {"id": str(sid), "$deleted": True}

    @classmethod
    def get_meta(cls, data):
        return {"sharding_key": data.get("sharding_key") or 0}

    @classmethod
    def filter_shard(cls, instance, n_instances):
        r = super().filter_shard(instance, n_instances)
        return {"meta.sharding_key": r["_id"]}

    @classmethod
    def is_moved(cls, meta, meta_filters) -> bool:
        return False

    @classmethod
    def on_change(cls, data) -> bool | None:
        if cls.F_DELETED in data or data["type"] != "managed_object":
            return None
        mo = ManagedObject.get_by_bi_id(data["id"])
        if mo.effective_metric_discovery_interval != int(data.get("discovery_interval")):
            mo.effective_metric_discovery_interval = int(data.get("discovery_interval"))
            mo.save()
        return True
