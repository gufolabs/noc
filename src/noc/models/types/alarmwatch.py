# ---------------------------------------------------------------------
# AlarmWatch model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import enum

# Third-party modules

# NOC modules


class Effect(enum.Enum):
    TT_SYSTEM = "tt_system"
    NOTIFICATION_GROUP = "notification_group"
    SUBSCRIPTION = "subscription"
    HANDLER = "handler"
    ALARM_JOB = "alarm_job"
    ESCALATION = "escalation"
    SEVERITY = "severity"
    STOP_CLEAR = "stop_clear"
    CLEAR_ALARM = "clear_alarm"
    REWRITE_ALARM_CLASS = "rewrite_ac"
