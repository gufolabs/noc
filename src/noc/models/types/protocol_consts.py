# ----------------------------------------------------------------------
# protocol constants
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re

PROTOCOL_DIRECTION_CODES = {">", "<", "*"}
rx_mode = re.compile(r"^(.+?)\s*\((.+)\)")
