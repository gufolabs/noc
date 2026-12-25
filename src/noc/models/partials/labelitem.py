# ---------------------------------------------------------------------
# LabelItem
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import BooleanField, StringField


class LabelItem(EmbeddedDocument):
    # Wildcard label, noc::<scope>::* is preferable
    label = StringField()
    is_required = BooleanField(default=False)
    is_key_label = BooleanField(default=False)
    # Store data in separate table column `store_field`, if not empty
    # store in `labels` field otherwise
    store_column = StringField()
    # Create separate view column `view_column`, if not empty.
    # Otherwise, create separate view column `store_column` if set.
    # Do not create view column otherwise.
    view_column = StringField()
    # Part of primary key, implies `store_column` if set
    is_primary_key = BooleanField(default=False)
    # Part of order key
    is_order_key = BooleanField(default=False)
    # Legacy path component, for transition period
    # Path position is determined by item position.
    # Do not set for newly created scopes
    is_path = BooleanField(default=False)

    def __str__(self) -> str:
        return str(self.label)

    @property
    def field_name(self):
        name = self.label[:-3]  # Strip ::*
        if name.startswith("noc::"):
            return name[5:]
        return name

    @property
    def label_prefix(self):
        return self.label[:-1]  # skip trailing *

    def to_json(self):
        r = {
            "label": self.label,
            "is_required": self.is_required,
            "is_key_label": self.is_key_label,
            "is_primary_key": self.is_primary_key,
            "is_order_key": self.is_order_key,
            "is_path": self.is_path,
        }
        if self.store_column:
            r["store_column"] = self.store_column
        if self.view_column:
            r["view_column"] = self.view_column
        return r
