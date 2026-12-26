# ----------------------------------------------------------------------
# Channel
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Future imports

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import (
    EmbeddedDocumentListField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.channel.types import ChannelKind, ChannelTopology
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.bi.document import DocumentBiSyncMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField

from .partials.channel_constraintitem import ConstraintItem  # noqa: F401
from .partials.paramitem import ParamItem  # noqa: F401
from .project import Project
from .remotesystem import RemoteSystem
from .subscriber import Subscriber
from .supplier import Supplier
from .techdomain import TechDomain


@on_delete_check(check=[("inv.Channel", "parent"), ("inv.Endpoint", "channel")])
class Channel(ModelIdMixin, DocumentByIdMixin, DocumentBiSyncMixin, Document, LabelMixin):
    """
    Channel.
    """

    meta = {
        "collection": "channels",
        "strict": False,
        "auto_create_index": False,
        "indexes": ["effective_labels"],
    }
    _model_id = "inv.Channel"

    name = StringField(unique=True, required=True)
    parent: Channel | None = PlainReferenceField("self", allow_blank=True)
    tech_domain: TechDomain = PlainReferenceField(TechDomain, required=True)
    description = StringField()
    project: Project | None = ForeignKeyField(Project)
    supplier: Supplier | None = PlainReferenceField(Supplier)
    subscriber: Subscriber | None = PlainReferenceField(Subscriber)
    kind = StringField(choices=[x.value for x in ChannelKind])
    topology = StringField(choices=[x.value for x in ChannelTopology])
    discriminator = StringField(required=False)
    labels = ListField(StringField())
    effective_labels = ListField(StringField())
    constraints = EmbeddedDocumentListField(ConstraintItem)
    params = EmbeddedDocumentListField(ParamItem)
    # Controller which created the channel
    controller = StringField(required=False)
    # Integration with external NRI and TT systems
    # Reference to remote system object has been imported from
    remote_system: RemoteSystem | None = PlainReferenceField(RemoteSystem)
    # Object id in remote system
    remote_id = StringField()

    def __str__(self) -> str:
        return self.name

    @property
    def is_unidirectional(self) -> bool:
        """
        Check if channel is unidirectional.
        """
        return self.topology in (
            ChannelTopology.UP2P.value,
            ChannelTopology.UBUNCH.value,
            ChannelTopology.UP2MP.value,
        )

    def on_before_delete(self) -> None:
        """
        Perform checks and clean up endpoints.
        """
        from .endpoint import Endpoint

        # Check channel is not used by other channels
        used = set()
        for ep in Endpoint.objects.filter(channel=self.id):
            if ep.used_by:
                for item in ep.used_by:
                    used.add(item.channel.name)
        if used:
            if len(used) <= 3:
                msg = f"Channel is used by: {', '.join(used)}"
            else:
                msg = f"Channel is used by {len(used)} channels"
            raise ValueError(msg)

        # Remove endpoints
        Endpoint.objects.filter(channel=self.id).delete()

        # Remove from used_by
        for ep in Endpoint.objects.filter(used_by__channel=self.id):
            ep.used_by = [i for i in ep.used_by if i.channel.id != self.id]
            ep.save()

    def update_params(self, **kwargs: dict[str, str | None]) -> bool:
        """
        Update channel parameters.

        Save when necessary.

        Returns:
            True: If channel has been modified.
            False: No changes.
        """
        changed = False
        new_params: list[ParamItem] = []
        # Update/Delete
        for item in self.params or []:
            new_value = kwargs.get(item.name)
            if new_value:
                if new_value != item.value:
                    changed = True
                new_params.append(ParamItem(name=item.name, value=new_value))
            else:
                changed = True  # Skip
        # Insert
        for name in set(kwargs) - {item.name for item in self.params or []}:
            if kwargs[name]:
                new_params.append(ParamItem(name=name, value=kwargs[name]))
                changed = True
        if changed:
            self.params = new_params
            self.save()

    def as_resource(self) -> str:
        """
        Convert channel to reference.

        Returns:
            Resource reference
        """
        return f"c:{self.id}"

    @classmethod
    def from_resource(cls, resource: str) -> tuple[Channel | None, str | None]:
        """
        Dereference from resource.

        Args:
            resource: Resource reference, only `c` scheme is supported.

        Returns:
            Tuple of Channel, connection name.

        Raises:
            ValueError: on invalid scheme.
        """
        if not resource.startswith("c:"):
            msg = "Invalid scheme"
            raise ValueError(msg)
        parts = resource[2:].split(":", 2)
        ch = Channel.get_by_id(parts[0])
        if not ch:
            return None, None
        return ch, None
