# ----------------------------------------------------------------------
# AgentType
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import enum


class AgentType(enum.Enum):
    NOC_AGENT = "noc_agent"
    GUFO_AGENT = "gufo_agent"
    ZABBIX_AGENT = "zabbix_agent"
    TELEGRAF = "telegraf"
    OTHER = "other"
    AUTO = "auto"
