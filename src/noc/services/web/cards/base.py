# ---------------------------------------------------------------------
# Base card handler
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import datetime as dt
import operator
from typing import Any

# Third-party modules
from gufo.loader import Loader
from jinja2 import Environment, Template

# NOC modules
from noc.config import config
from noc.core.i18n import t
from noc.core.perf import metrics
from noc.models.useraccess import UserAccess
from noc.services.web.base.card import get_card_template_path


class BaseCard:
    name = None
    default_template_name = "default"
    template_cache = {}  # name -> Template instance
    actions = []
    model = None
    DEFAULT_MO_TITLE_TEMPLATE = "{{ object.object_profile.name }}: {{ object.name }}"
    DEFAULT_SERVICE_TITLE_TEMPLATE = (
        "{% if object.profile.glyph %}<i class='{{ object.profile.glyph }}'></i> "
    )
    DEFAULT_SERVICE_TITLE_TEMPLATE += "{%endif %}{{ object.profile.name }}: {{ object.order_id }}"
    # Card javascript
    card_js = []
    card_css = []

    class RedirectError(Exception):
        pass

    class NotFoundError(Exception):
        pass

    def __init__(self, handler, id) -> None:
        self.handler = handler
        self.id = id
        self.object = self.dereference(id)

    @property
    def current_user(self):
        return self.handler.current_user

    def get_user_domains(self):
        return UserAccess.get_domains(self.current_user)

    def get_object(self, id):
        if self.model is None:
            return None
        if hasattr(self.model, "get_by_id"):
            return self.model.get_by_id(id)
        return self.model.objects.get(pk=id)

    @classmethod
    def redirect(cls, url) -> None:
        """
        Redirect to another card.
        Can only be called within dereference method
        Raises:
            RedirectError: always
        """
        raise cls.RedirectError(url)

    def dereference(self, id):
        """
        Resolve object by id.
        When redirect method called within, card will be redirected
        Raises:
            NotFoundError: if object is not found
        """
        if self.model and id != "ajax":
            try:
                return self.get_object(id)
            except self.model.DoesNotExist as e:
                metrics["error", ("type", "no_such_object")] += 1
                raise self.NotFoundError from e
        return None

    def get_data(self) -> dict[str, Any] | None:
        """
        Returns template data
        """
        return {}

    def get_ajax_data(self, **kwargs) -> None:
        """
        Returns dynamic ajax variables
        """

    def get_template_name(self):
        """
        Calculate and return template name
        """
        return self.default_template_name

    def get_template(self):
        """
        Return Template instance
        """
        name = self.get_template_name()
        if name not in self.template_cache:
            self.template_cache[name] = None
            template_path = get_card_template_path(name + ".html.j2")
            if template_path.is_file():
                env = Environment()
                env.globals["t"] = t
                env.filters.update(
                    {
                        "managed_object_title": self.f_managed_object_title,
                        "service_title": self.f_service_title,
                        "logical_status": self.f_logical_status,
                        "timestamp": self.f_timestamp,
                        "glyph_summary": self.f_glyph_summary,
                        "object_location": self.f_object_location,
                        "object_console": self.f_object_console,
                    }
                )
                with template_path.open("r", encoding="utf-8") as f:
                    self.template_cache[name] = env.from_string(f.read())
        return self.template_cache[name]

    def render(self):
        template = self.get_template()
        if template:
            data = self.get_data()
            if data is not None:
                return template.render(**data)
        return None

    @classmethod
    def f_managed_object_title(cls, obj):
        """
        Convert managed object instance to title
        using profile card_title_template
        """
        title_tpl = obj.object_profile.card_title_template or cls.DEFAULT_MO_TITLE_TEMPLATE
        return Template(title_tpl).render({"object": obj})

    @classmethod
    def f_service_title(cls, obj):
        """
        Convert service object instance to title
        using profile card_title_template
        """
        title_tpl = obj.profile.card_title_template or cls.DEFAULT_SERVICE_TITLE_TEMPLATE
        return Template(title_tpl).render({"object": obj})

    @classmethod
    def f_timestamp(cls, ts):
        """
        Convert to readable timestamp like YYYY-MM-DD HH:MM:SS
        """
        if isinstance(ts, dt.datetime):
            return ts.strftime("%Y-%m-%d %H:%M:%S")
        return ts

    @classmethod
    def f_logical_status(cls, s):
        return {
            "P": "Planned",
            "p": "Provisioning",
            "T": "Testing",
            "R": "Ready",
            "S": "Suspended",
            "r": "Removing",
            "C": "Closed",
            "U": "Unknown",
        }.get(s, "Unknown")

    @classmethod
    def f_glyph_summary(cls, s, collapse: bool = False):
        def get_summary(d, profile):
            v = []
            if hasattr(profile, "show_in_summary"):

                def show_in_summary(p):
                    return p.show_in_summary

            else:

                def show_in_summary(p) -> bool:
                    return True

            for p, c in sorted(d.items(), key=lambda x: -x[1]):
                pv = profile.get_by_id(p)
                if pv and show_in_summary(pv):
                    if collapse and c < 2:
                        badge = ""
                    else:
                        badge = f' <span class="badge">{c}</span>'
                    order = getattr(pv, "display_order", 100)
                    v.append(
                        (
                            (order, -c),
                            f'<i class="{pv.glyph}" title="{pv.name}"></i>{badge}',
                        )
                    )
            return " ".join(i[1] for i in sorted(v, key=operator.itemgetter(0)))

        if not isinstance(s, dict):
            return ""
        r = []
        if "subscriber" in s:
            # NOC modules
            from noc.models.subscriberprofile import SubscriberProfile

            r.append(get_summary(s["subscriber"], SubscriberProfile))
        if "service" in s:
            # NOC modules
            from noc.models.serviceprofile import ServiceProfile

            r.append(get_summary(s["service"], ServiceProfile))
        if s.get("fresh_alarms"):
            r.append(
                f'<i class="fa fa-exclamation-triangle"></i><span class="badge">{s["fresh_alarms"]["FreshAlarm"]}</span>'
            )
        r = [x for x in r if x]
        return "&nbsp;".join(r)

    @classmethod
    def f_object_location(cls, object):
        """
        Returns managed object location
        """
        # NOC modules
        from noc.models.object import Object

        if isinstance(object, dict) and "container" in object:
            container = Object.get_by_id(object["container"]) if object["container"] else None
        else:
            container = object.container
        if not container:
            metrics["error", ("type", "no_such_container")] += 1
            return t("label-n-a")
        path = []
        c = container
        while c:
            if "address" in c.data:
                if c.data["address"]["text"]:
                    path.append(c.data["address"]["text"])
                    break
            if c.name:
                path.append(c.name)
            c = c.container
            if c:
                c = Object.get_by_id(c.id)
        if not path:
            metrics["error", ("type", "no_such_path")] += 1
            return t("label-n-a")
        return ", ".join(reversed(path))

    @classmethod
    def f_object_console(cls, object) -> str:
        s = {1: "telnet", 2: "ssh", 3: "http", 4: "https"}[object.scheme]
        return f"<a href='{s}://{object.address}/'><i class='fa fa-terminal'></i> {s.upper()}</a>"

    @staticmethod
    def update_dict(s, d) -> None:
        for k in d:
            if k in s:
                s[k] += d[k]
            else:
                s[k] = d[k]


card_loader = Loader[type[BaseCard]](
    bases=config.iter_customized_bases("noc.services.web.cards"),
    exclude=("base",),
)
