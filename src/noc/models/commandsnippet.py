# ----------------------------------------------------------------------
# CommandSnippet model
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
import re
import shlex
from typing import ClassVar

# Third-party modules
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.template import Context, Template

# NOC modules
from noc.core.model.base import NOCModel
from noc.core.model.fields import DocumentReferenceField
from noc.core.model.mixins.by_id.model import ModelByIdMixin
from noc.core.model.mixins.label import LabelMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin

from .permission import Permission
from .resourcegroup import ResourceGroup


class CommandSnippet(ModelIdMixin, ModelByIdMixin, NOCModel, LabelMixin):
    """
    Command snippet

    Attributes:
        snippet: Code snippet template
        name: Name
        description: Description
        change_configuration: Change configuration
        is_enabled: Is Enabled?
        timeout: Timeout (sec)
        require_confirmation: Require Confirmation
        ignore_cli_errors: Ignore CLI errors
        permission_name: Permission Name
        display_in_menu: Show in menu
    """

    class Meta:
        db_table = "commandsnippet"
        app_label = "sa"
        ordering = ["name"]

    _model_id = "sa.CommandSnippet"
    enable_setting: ClassVar[str | None] = "enable_commandsnippet"

    name = models.CharField(max_length=128, unique=True)
    description = models.TextField()
    snippet = models.TextField()
    change_configuration = models.BooleanField(default=False)
    resource_group: ResourceGroup = DocumentReferenceField(ResourceGroup)
    is_enabled = models.BooleanField(default=True)
    timeout = models.IntegerField(default=60)
    require_confirmation = models.BooleanField(default=False)
    ignore_cli_errors = models.BooleanField(default=False)
    # Restrict access to snippet if set
    # effective permission name will be sa:runsnippet:<permission_name>
    permission_name = models.CharField(max_length=64, null=True, blank=True)
    display_in_menu = models.BooleanField(default=False)
    labels = ArrayField(models.CharField(max_length=250), blank=True, null=True, default=list)
    effective_labels = ArrayField(
        models.CharField(max_length=250), blank=True, null=True, default=list
    )

    def __str__(self) -> str:
        return self.name

    rx_var = re.compile(r"{{\s*([^|}]+?)\s*(?:\|.+?)?}}", re.MULTILINE)
    rx_vartag = re.compile(
        r"\{%\s*var\s+(?P<name>\S+)\s+(?P<type>\S+)(?P<rest>.*)\s*%\}", re.MULTILINE
    )

    @property
    def vars(self):
        """
        Variables used in snippet. Returns dict
        name -> {type: , required: }
        """
        vars = {}
        # Search for {{ var }}
        for v in self.rx_var.findall(self.snippet):
            if "." in v:
                v = v.split(".", 1)[0]
            if v != "object":
                vars[v] = {"type": "str", "required": True, "label": v}
        # Search for {% var <name> <type> %}
        for match in self.rx_vartag.finditer(self.snippet):
            name, type, rest = match.groups()
            vars[name] = {"type": type, "required": True, "label": name}
            if rest:
                for a in shlex.split(rest.strip()):
                    k, v = a.split("=", 1)
                    if k == "label":
                        vars[name][k] = v
        return vars

    def expand(self, data) -> str:
        """
        Expand snippet with variables
        """
        return Template(self.snippet).render(Context(data))

    @property
    def effective_permission_name(self):
        if self.permission_name:
            return "sa:runsnippet:" + self.permission_name
        return "sa:runsnippet:default"

    def save(self, *args, **kwargs) -> None:
        super().save(*args, **kwargs)
        # Create permission if required
        if self.permission_name:
            try:
                Permission.objects.get(name=self.effective_permission_name)
            except Permission.DoesNotExist:
                Permission(name=self.effective_permission_name).save()
