# ----------------------------------------------------------------------
# GrafanaDS API ManagedObject endpoint
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import datetime as dt
from time import mktime
from typing import Any, cast

# Third-party modules
from fastapi import APIRouter
from fastapi.exceptions import HTTPException

# NOC modules
from noc.models import get_model
from noc.models.activealarm import ActiveAlarm
from noc.models.alarmclass import AlarmClass
from noc.models.archivedalarm import ArchivedAlarm
from noc.models.interface import Interface
from noc.models.managedobject import ManagedObject
from noc.models.user import User
from noc.models.useraccess import UserAccess

from ..jsonds import JsonDSAPI
from ..models.jsonds import AnnotationSection
from ..models.managedobject import QueryPayloadItem, VariablePayloadItem

router = APIRouter()


class ManagedObjectJsonDS(JsonDSAPI):
    api_name = "managedobject"
    query_payload = QueryPayloadItem
    variable_payload = VariablePayloadItem

    def resolve_payload_options(
        self,
        metric,
        name,
        user,
        payload: dict[str, str] | None = None,
    ) -> list[dict[str, str]]:
        if name == "metric":
            return super().get_metrics()
        if name == "managed_object":
            return [
                {"label": mo[0], "value": mo[1]}
                for mo in ManagedObject.objects.filter(is_managed=True)
                .values_list("name", "bi_id")
                .order_by("id")[:10000]
            ]
        if name == "interface":
            mo = ManagedObject.get_by_bi_id(int(payload["managed_object"]))
            return [
                {"label": iface.name, "value": iface.name}
                for iface in Interface.objects.filter(managed_object=mo, type="physical")
            ]
        return []

    @staticmethod
    def resolve_object_query(
        model_id, value, query_function: list[str] | None = None, user: User = None
    ) -> Any | None:
        """
        Resolve object in Query by Value
        """
        model = get_model(model_id)
        obj = model.objects.filter(name__contains=value).first()
        if obj is not None and model_id == "sa.ManagedObject":
            mo = cast("ManagedObject", obj)
            if not user.is_superuser and mo.administrative_domain.id not in UserAccess.get_domains(
                user
            ):
                raise HTTPException(status_code=404, detail="Not Access to requested device")
        return obj

    @staticmethod
    def iter_alarms_annotations(
        annotation: AnnotationSection,
        f: dt.datetime,
        t: dt.datetime,
        user: User = None,
    ):
        mo = ManagedObject.get_by_id(int(annotation.query))
        if not mo:
            raise HTTPException(status_code=404, detail="Managed Object Does Not Exists")
        if not user.is_superuser and mo.administrative_domain.id not in set(
            UserAccess.get_domains(user)
        ):
            raise HTTPException(status_code=404, detail="ManagedObject not Permission")
        for ac in (ActiveAlarm, ArchivedAlarm):
            q = {"managed_object": mo.id}
            if ac.status == "A":
                q["timestamp"] = {"$gte": f, "$lte": t}
            else:
                q["$or"] = [
                    {"timestamp": {"$gte": f, "$lte": t}},
                    {"clear_timestamp": {"$gte": f, "$lte": t}},
                ]
            c = ac._get_collection()
            for d in c.find(
                q,
                {
                    "_id": 1,
                    "managed_object": 1,
                    "alarm_class": 1,
                    "timestamp": 1,
                    "clear_timestamp": 1,
                },
            ):
                if f <= d["timestamp"] <= t:
                    ac = AlarmClass.get_by_id(d["alarm_class"])
                    yield {
                        "annotation": annotation,
                        "time": mktime(d["timestamp"].timetuple()) * 1000
                        + d["timestamp"].microsecond / 1000,
                        "title": ac.name if ac else "",
                        # "tags": X,
                        # "text": X
                    }
                if "clear_timestamp" in d and f <= d["clear_timestamp"] <= t:
                    ac = AlarmClass.get_by_id(d["alarm_class"])
                    yield {
                        "annotation": annotation,
                        "time": mktime(d["timestamp"].timetuple()) * 1000
                        + d["timestamp"].microsecond / 1000,
                        "title": f"[CLEAR] {ac.name if ac else ''}",
                        # "tags": X,
                        # "text": X
                    }


# Install endpoints
ManagedObjectJsonDS(router)
