# ---------------------------------------------------------------------
# Add Workflow to ManagedObjectProfile
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# NOC modules
from noc.core.migration.base import BaseMigration
from noc.core.model.fields import DocumentReferenceField


class Migration(BaseMigration):
    """Add the workflow reference to profiles.

    Add the workflow reference to managed object profiles and set the default
    workflow.
    """

    aliases = ["sa.0246_managedobjectprofile_add_workflow"]
    WF_DEFAULT = "641b35e6fa01fd032a1f61ef"

    def migrate(self) -> None:
        self.db.add_column(
            "sa_managedobjectprofile",
            "workflow",
            # If set null and blank to False, after remove Default Workflow default value be broken
            DocumentReferenceField("wf.Workflow", null=True, blank=True),
        )
        self.db.execute("UPDATE sa_managedobjectprofile SET workflow=%s", [self.WF_DEFAULT])
