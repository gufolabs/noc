# ----------------------------------------------------------------------
# lowercase stencil filenames
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration


class Migration(BaseMigration):
    """Normalize the stencil shape filenames.

    Normalize the shape field to a title-case stencil filename on profiles and
    managed objects.
    """

    aliases = ["sa.0171_lowercase_stencil_filenames"]

    def migrate(self) -> None:
        self.db.execute(
            """update sa_managedobjectprofile
            set shape=upper(substring(shape from 1 for 1))||lower(substring(shape from 2 for length(shape)))"""
        )
        self.db.execute(
            """update sa_managedobject
            set shape=upper(substring(shape from 1 for 1))||lower(substring(shape from 2 for length(shape)))"""
        )
