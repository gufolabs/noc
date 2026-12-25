# ---------------------------------------------------------------------
# Template model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.db import models

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .template import Template
from .user import User


class SystemTemplate(ModelIdMixin, ModelByIdMixin, NOCModel):
    """
    Attributes:
        name: Name
        description: Description
        template: Template
    """

    class Meta:
        app_label = "main"
        db_table = "systemtemplate"
        ordering = ["name"]

    _model_id = "main.SystemTemplate"

    name = models.CharField(max_length=64, unique=True)
    description = models.TextField(null=True, blank=True)
    template: Template = models.ForeignKey(Template, on_delete=models.CASCADE)

    def __str__(self) -> str:
        return str(self.name)

    def render_subject(self, LANG=None, **kwargs):
        return self.template.render_subject(lang=LANG, **kwargs)

    def render_body(self, LANG=None, **kwargs):
        return self.template.render_body(lang=LANG, **kwargs)

    @classmethod
    def notify_users(cls, name, users, **kwargs) -> None:
        """
        Send notifications via template to users
        Args:
            name: System template name
            users: List of User instances or id's
        """
        # Find system template by name
        try:
            t = cls.objects.get(name=name)  # noqa: F841
        except cls.DoesNotExist:
            return
        # Fix users
        u_list = []
        for u in users:
            match u:
                case int():
                    try:
                        u_list.append(User.objects.get(id=u))
                    except User.DoesNotExist:
                        continue
                case str():
                    u_list.append(User.objects.get(username=u))
                case User():
                    u_list.append(u)
        # Left only active users
        u_list = [u for u in u_list if u.is_active]
        # Send notifications
        # @todo: Really send notification
