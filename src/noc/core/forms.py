# ---------------------------------------------------------------------
# Forms wrapper
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from django.forms import Form
from django.forms.boundfield import BoundField
from django.forms.widgets import CheckboxInput
from django.utils.html import escape


class NOCBoundField(BoundField):
    """
    Bound field with django-admin like label-tag
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.is_checkbox = isinstance(self.field.widget, CheckboxInput)

    def label_tag(self, contents=None, attrs=None, label_suffix=None, tag=None):
        if not contents:
            contents = escape(self.field.label or self.name) + (":" if not self.is_checkbox else "")
        classes = []
        if self.is_checkbox:
            classes.append("vCheckboxLabel")
        if self.field.required:
            classes.append("required")
        if classes:
            attrs = attrs.copy() if attrs else {}
            attrs["class"] = " ".join(classes)
        return super().label_tag(contents=contents, attrs=attrs, label_suffix=label_suffix, tag=tag)


class NOCForm(Form):
    """
    Form wrapper returning NOCBoundField items
    """

    class Media:
        css = {"all": ["/ui/pkg/django-media/admin/css/forms.css"]}

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.disabled_fields = set()

    def disable_field(self, name) -> None:
        self.disabled_fields.add(name)

    def __iter__(self):
        for name, field in self.fields.items():
            if name not in self.disabled_fields:
                yield NOCBoundField(self, field, name)
