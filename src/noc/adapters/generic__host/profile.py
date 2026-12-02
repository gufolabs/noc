# ---------------------------------------------------------------------
# Generic.Host
# Dummb profile to allow managed object creating
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.profile.base import BaseProfile


class GenericHostProfile(BaseProfile):
    name = "Generic.Host"
