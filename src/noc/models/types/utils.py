# ---------------------------------------------------------------------
# FM models utils
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from bson import ObjectId


def get_alarm(alarm_id) -> ActiveAlarm | ArchivedAlarm:
    """
    Get alarm by alarm_id
    """
    for ac in (ActiveAlarm, ArchivedAlarm):
        a = ac.objects.filter(id=alarm_id).first()
        if a:
            return a
    return None


def get_severity(alarms):
    """
    Return severity CSS class name for the alarms
    Args:
        alarms: Single instance or list of alarms
    """

    def f(a):
        if hasattr(a, "id"):
            return a.id
        if isinstance(a, str):
            return ObjectId(a)
        return a

    severity = 0
    if not isinstance(alarms, list):
        alarms = [alarms]
    al = [f(x) for x in alarms]
    for ac in (ActiveAlarm, ArchivedAlarm):
        if len(al) == 1:
            q = {"_id": al[0]}
        else:
            q = {"_id": {"$in": al}}
        for d in ac._get_collection().find(q, {"severity": 1}):
            severity = max(severity, d["severity"])
            al.remove(d["_id"])
        if not al:
            break
    return severity


from ..activealarm import ActiveAlarm
from ..archivedalarm import ArchivedAlarm
