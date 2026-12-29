# ---------------------------------------------------------------------
# ExtDocApplication implementation
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import re
import uuid
from functools import reduce
from pathlib import Path
from typing import Any

# Third-party modules
from django.http import HttpRequest, HttpResponse
from mongoengine.errors import NotUniqueError, ValidationError
from mongoengine.fields import (
    BinaryField,
    BooleanField,
    DynamicField,
    EmbeddedDocumentField,
    EmbeddedDocumentListField,
    EnumField,
    GeoPointField,
    ListField,
    ObjectIdField,
    ReferenceField,
    StringField,
)
from mongoengine.queryset import Q

# NOC modules
from noc.core.adapters.base import (
    BooleanParameter,
    DictParameter,
    DocumentParameter,
    EmbeddedDocumentParameter,
    GeoPointParameter,
    ListOfParameter,
    ModelParameter,
    ObjectIdParameter,
)
from noc.core.collection.base import Collection
from noc.core.collection.config import get_collection_config, has_collection_config
from noc.core.middleware.tls import get_user
from noc.core.mongo.fields import (
    DateField,
    ForeignKeyField,
    ForeignKeyListField,
    PlainReferenceField,
    PlainReferenceListField,
)
from noc.core.protocols.get_css_class import GetCssClass
from noc.core.text import ensure_match
from noc.core.validators import is_int, is_uuid
from noc.models.label import Label
from noc.models.modelprotectionprofile import ModelProtectionProfile
from noc.models.permission import Permission

from .api import api, view
from .extapplication import ExtApplication

__all__ = ["CategoryTreeMixin", "ExtDocApplication", "api", "view"]

CATEGORY_SEPARATOR = " | "


def category_name(name: str) -> str:
    """
    Get direct category of a document by its name.

    The category is everything up to the last " | " separator,
    so "Network | LLDP" for "Network | LLDP | Vlan_Absent".
    Names without a separator are their own category.

    Args:
        name: Document name

    Returns:
        Category path
    """
    return name.rsplit(CATEGORY_SEPARATOR, 1)[0] if CATEGORY_SEPARATOR in name else name


def category_regex(category: str) -> str:
    """
    Build an anchored name regex matching a category.

    Matches documents whose direct category is the given path:
    the category itself and its direct children only.
    "Network | LLDP" matches "Network | LLDP" and "Network | LLDP | X",
    but not "Network | LLDP | X | Y".

    Args:
        category: Category path

    Returns:
        Regular expression for the ``name`` field
    """
    sep = re.escape(CATEGORY_SEPARATOR)
    return rf"^{re.escape(category)}($|{sep}(?!.*{sep}).*)$"


class CategoryTreeMixin:
    """
    Name-derived category tree for ExtDocApplication subclasses.

    The category is a pure function of the document name, so no separate
    category entity or field is required. Tree node id is the category
    path itself; the ``category`` grid filter is translated into a name query.
    """

    def cleaned_query(self, q):
        if "category" in q:
            q["name__regex"] = category_regex(str(q["category"]))
            del q["category"]
        return super().cleaned_query(q)

    @api.get(r"^tree_lookup/$", access="lookup")
    def api_lookup_tree(self, request: HttpRequest) -> dict[str, Any]:
        names = [d.name for d in self.model.objects.only("name") if d.name]
        data = self.get_category_nodes(names, request.GET.get("parent"))
        return {"total": len(data), "status": True, "data": data}

    @staticmethod
    def get_category_nodes(names: list[str], parent: str | None = None) -> list[dict]:
        """
        Compute category tree nodes for a level.

        Args:
            names: Document names
            parent: Parent node path, or None for the root level

        Returns:
            List of {"id": category path, "label": node label} pairs
        """
        if parent is None:
            nodes = {n.split(CATEGORY_SEPARATOR)[0] for n in names}
            return [{"id": i, "label": i} for i in sorted(nodes)]
        prefix = parent + CATEGORY_SEPARATOR
        nodes = set()
        for n in names:
            if n.startswith(prefix):
                nodes.add(prefix + n[len(prefix) :].split(CATEGORY_SEPARATOR)[0])
        return [{"id": i, "label": i.rsplit(CATEGORY_SEPARATOR, 1)[-1]} for i in sorted(nodes)]


class ExtDocApplication(ExtApplication):
    model: Any  # Document model to expose, set by site at registration
    icon = "icon_application_view_list"
    query_fields = []  # Use all unique fields by default
    query_condition = "startswith"
    int_query_fields = []  # Integer fields for exact match
    clean_fields = {"id": ObjectIdParameter()}  # field name -> Parameter instance
    parent_field = None  # Tree lookup
    parent_model = None
    # Set of sensitive fields. "secret" permission is required to show of modify
    secret_fields = None
    lookup_default = [{"id": "Leave unchanged", "label": "Leave unchanged"}]
    ignored_fields = {"id", "bi_id", "state"}
    SECRET_MASK = "********"
    # Add `__label` items
    field_labels = {}  # field_name -> callable(field_value) -> result

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.pk = "id"  # @todo: detect properly
        self.has_uuid = False
        # Prepare field converters
        self.clean_fields = self.clean_fields.copy()  # name -> Parameter
        for name, f in self.model._fields.items():
            match f:
                case BooleanField():
                    self.clean_fields[name] = BooleanParameter()
                case GeoPointField():
                    self.clean_fields[name] = GeoPointParameter()
                case ForeignKeyListField():
                    self.clean_fields[f.name] = ListOfParameter(
                        element=ModelParameter(f.document_type)
                    )
                case ForeignKeyField():
                    self.clean_fields[f.name] = ModelParameter(f.document_type, required=f.required)
                case EmbeddedDocumentListField():
                    self.clean_fields[f.name] = ListOfParameter(
                        element=EmbeddedDocumentParameter(f.field.document_type)
                    )
                case ListField():
                    match f.field:
                        case EmbeddedDocumentField():
                            self.clean_fields[f.name] = ListOfParameter(
                                element=EmbeddedDocumentParameter(f.field.document_type)
                            )
                        case ReferenceField():
                            dt = f.field.document_type_obj
                            if dt == "self":
                                dt = self.model
                            self.clean_fields[f.name] = ListOfParameter(
                                element=DocumentParameter(dt, required=f.required)
                            )
                case EmbeddedDocumentField():
                    self.clean_fields[f.name] = EmbeddedDocumentParameter(f.document_type)
                case ReferenceField():
                    dt = f.document_type_obj
                    if dt == "self":
                        dt = self.model
                    self.clean_fields[f.name] = DocumentParameter(dt, required=f.required)
            if f.primary_key:
                self.pk = name
            if name == "uuid":
                self.has_uuid = True
        if not self.query_fields:
            self.query_fields = []
            for name, field in self.model._fields.items():
                if not field.unique:
                    continue
                match field:
                    case StringField():
                        self.query_fields.append(f"{name}__{self.query_condition}")
        self.unique_fields = [n for n, f in self.model._fields.items() if f.unique]
        # Install JSON API call when necessary
        if has_collection_config(self.model):
            self.json_collection = get_collection_config(self.model).name
        else:
            self.json_collection = None
        if (
            self.has_uuid
            and hasattr(self.model, "to_json")
            and not hasattr(self, "api_to_json")
            and not hasattr(self, "api_save_json")
            and not hasattr(self, "api_json")
        ):
            self.add_view(
                "api_json",
                self._api_to_json,
                url=r"^(?P<id>[0-9a-f]{24})/json/$",
                method=["GET"],
                access="read",
                api=True,
            )
            self.add_view(
                "api_save_json",
                self._api_save_json,
                url=r"^(?P<id>[0-9a-f]{24})/json/$",
                method=["POST"],
                access="write",
                api=True,
            )
            self.add_view(
                "api_share_info",
                self._api_share_info,
                url=r"^(?P<id>[0-9a-f]{24})/share_info/$",
                method=["GET"],
                access="read",
                api=True,
            )
        if self.json_collection:
            self.bulk_fields.append(self._bulk_field_is_builtin)
        # Additional custom fields
        self.custom_fields = {}
        # row_class field
        self.supports_css_class = isinstance(self.model, GetCssClass)
        if self.supports_css_class:
            self.custom_fields["row_class"] = self._get_row_class
        # Find field_* and populate custom fields
        for fn in [n for n in dir(self) if n.startswith("field_")]:
            h = getattr(self, fn)
            if callable(h):
                self.custom_fields[fn[6:]] = h

    def get_permissions(self):
        p = super().get_permissions()
        if self.secret_fields:
            p.add(f"{self.get_app_id().replace('.', ':')}:secret")
        return p

    def get_custom_fields(self):
        # NOC modules
        from noc.models.customfield import CustomField

        return list(CustomField.table_fields(self.model._get_collection_name()))

    def get_launch_info(self, request):
        li = super().get_launch_info(request)
        if self.json_collection:
            li["params"]["collection"] = self.json_collection
        cf = self.get_custom_fields()
        if cf:
            li["params"].update(
                {
                    "cust_model_fields": [f.ext_model_field for f in cf],
                    "cust_grid_columns": [f.ext_grid_column for f in cf],
                    "cust_form_fields": [f.ext_form_field for f in cf if not f.is_hidden],
                }
            )
        if self.model:
            li["params"]["protected_field"] = ModelProtectionProfile.get_effective_permissions(
                model_id=self.model.get_model_id(), user=request.user
            )
        return li

    def get_Q(self, request, query):
        """
        Prepare Q statement for query
        """

        def get_q(f):
            if f == "uuid":
                if is_uuid(query):
                    return f
                return None
            if "__" not in f:
                return f"{f}__{self.query_condition}"
            return f

        qfx = [get_q(f) for f in self.query_fields]
        qfx = [x for x in qfx if x]
        q = reduce(lambda x, y: x | Q(**{get_q(y): query}), qfx[1:], Q(**{qfx[0]: query}))
        if self.int_query_fields and is_int(query):
            v = int(query)
            for f in self.int_query_fields:
                q |= Q(**{f: v})
        return q

    def queryset(self, request, query=None):
        """
        Filter records for lookup
        """
        if query and self.query_fields:
            return self.model.objects.filter(self.get_Q(request, query))
        return self.model.objects.all()

    def clean(self, data: dict):
        """
        Clean up input data
        Args:
            data: dict of parameters
        Returns:
            dict of cleaned parameters of raised ValueError
        """
        # Strip ignored fields and convert empty strings to None
        data = {
            str(k): data[k] if data[k] != "" else None
            for k in data
            if k not in self.ignored_fields
            and self.has_field_editable(k)  # Protect individually fields
        }
        # Protect sensitive fields
        if self.secret_fields and not self.has_secret():
            for f in self.secret_fields:
                if f in data:
                    del data[f]
        # Clean up fields
        for f in self.clean_fields:
            if f in data:
                data[f] = self.clean_fields[f].clean(data[f])
        return data

    def cleaned_query(self, q):
        q = q.copy()
        for p in self.ignored_params:
            if p in q:
                del q[p]
        for p in (
            self.limit_param,
            self.page_param,
            self.start_param,
            self.format_param,
            self.sort_param,
            self.query_param,
            self.only_param,
        ):
            if p in q:
                del q[p]
        # Extract IN
        # extjs not working with same parameter name in query
        for p in list(q.keys()):
            if p.endswith("__in") and self.rx_oper_splitter.match(p):
                field = ensure_match(self.rx_oper_splitter, p).group("field") + "__in"
                if field not in q:
                    q[field] = [q[p]]
                else:
                    q[field].append(q[p])
                del q[p]
        # Normalize parameters
        for p in q:
            if p.endswith("__exists"):
                v = BooleanParameter().clean(q[p])
                q[p] = v
            elif p in self.clean_fields:
                q[p] = self.clean_fields[p].clean(q[p])
        # @todo: correct __ lookups
        if any(p for p in q if p.endswith("__referred")):
            del q[p]
        # builtin
        is_builtin = q.pop("is_builtin", None)
        if self.json_collection and is_builtin in ("true", "false"):
            builtins = [uuid.UUID(x) for x in Collection.get_builtins(self.json_collection)]
            if is_builtin == "true":
                q["uuid__in"] = builtins
            else:
                q["uuid__nin"] = builtins
        return q

    def has_secret(self):
        """
        Check current user has *secret* permission on given app
        """
        perm_name = f"{self.get_app_id().replace('.', ':')}:secret"
        return perm_name in Permission.get_effective_permissions(get_user())

    def set_file(self, files, o, file_attrs=None) -> bool:
        """
        Proccessed uploaded file
        """
        return True

    def has_field_editable(self, field):
        return ModelProtectionProfile.has_editable(self.model.get_model_id(), get_user(), field)

    def instance_to_dict_list(self, o, fields=None, nocustom: bool = False):
        return self.instance_to_dict(o, fields=fields, nocustom=False)

    def instance_to_dict(self, o, fields=None, nocustom: bool = False):
        r = {}
        for n, f in o._fields.items():
            if fields and n not in fields:
                continue
            v = getattr(o, n)
            if v is not None:
                v = f.to_python(v)
            if v is not None:
                if self.secret_fields and n in self.secret_fields and not self.has_secret():
                    # Sensitive fields (limit view only to *secret* permission)
                    v = self.SECRET_MASK
                elif f.name == "bi_id":
                    # Long integer send as string
                    v = str(v)
                else:
                    match f:
                        case GeoPointField():
                            pass
                        case EnumField():
                            r[f"{f.name}__label"] = v.name
                            v = v.value
                        case ForeignKeyListField():
                            v = [{"label": str(vv.name), "id": vv.id} for vv in v]
                        case PlainReferenceListField():
                            v = [{"label": str(vv.name), "id": str(vv.id)} for vv in v]
                        case ForeignKeyField():
                            r[f"{f.name}__label"] = str(v)
                            v = v.id
                        case PlainReferenceField() | ReferenceField():
                            r[f"{f.name}__label"] = str(v)
                            if hasattr(v, "id"):
                                v = str(v.id)
                            else:
                                v = str(v)
                        case _ if f.name in self.field_labels:
                            r[f"{f.name}__label"] = self.field_labels[f.name](v)
                        case ListField(field=StringField()) if f.name in {
                            "labels",
                            "effective_labels",
                            "default_labels",
                        }:
                            v = sorted(
                                [self.format_label(ll) for ll in Label.from_names(v)],
                                key=lambda x: x["display_order"],
                            )
                        case ListField() | EmbeddedDocumentListField():
                            match getattr(f, "field", None):
                                case EmbeddedDocumentField():
                                    v = [self.instance_to_dict(vv, nocustom=True) for vv in v]
                                case ReferenceField():
                                    v = [{"label": str(vv), "id": str(vv.id)} for vv in v]
                                case ObjectIdField():
                                    v = [str(vv) for vv in v]
                        case EmbeddedDocumentField():
                            v = self.instance_to_dict(v, nocustom=True)
                        case BinaryField():
                            v = repr(v)
                        case DateField():
                            if v:
                                v = v.strftime("%Y-%m-%d")
                            else:
                                v = None
                        case DynamicField() if isinstance(v, list):
                            v = [str(x) for x in v]
                        case _:
                            if not isinstance(v, (bool, dict, int, str)):
                                if hasattr(v, "id"):
                                    v = v.id
                                else:
                                    v = v.decode() if isinstance(v, bytes) else str(v)
            elif v is None:
                match f:
                    case ForeignKeyListField():
                        v = []
            r[n] = v
        # Add custom fields
        if not nocustom:
            for f in self.custom_fields:
                r[f] = self.custom_fields[f](o)
        return r

    def instance_to_lookup(self, o, fields=None):
        r = {"id": str(o.id), "label": str(o)}
        if self.supports_css_class:
            r["row_class"] = o.get_css_class() or ""
        return r

    @api.get(r"^$", access="read")
    def api_list(self, request: HttpRequest):
        return self.list_data(request, self.instance_to_dict_list)

    @api.get(r"^lookup/$", access="lookup")
    def api_lookup(self, request: HttpRequest):
        try:
            return self.list_data(request, self.instance_to_lookup)
        except ValueError:
            return self.response(self.lookup_default, status=self.OK)

    @api.get(r"^tree_lookup/$", access="lookup")
    def api_lookup_tree(self, request: HttpRequest):
        def trim(s):
            return str(s).rsplit(" | ")[-1]

        if not self.parent_field:
            return None
        q = {str(k): v[0] if len(v) == 1 else v for k, v in request.GET.lists()}
        model = self.parent_model or self.model
        parent = q.get("parent")
        if not parent:
            qs = {f"{self.parent_field}__exists": False}
        else:
            qs = {f"{self.parent_field}": parent}
        data = model.objects.filter(**qs)
        ordering = self.default_ordering
        if ordering:
            data = data.order_by(*ordering)
        count = data.count()
        data = [{"id": str(o.id), "label": trim(o)} for o in data]
        return {"total": count, "status": True, "data": data}

    @api.post("^$", access="create")
    def api_create(self, request: HttpRequest):
        is_json = self.site.is_json(request.META.get("CONTENT_TYPE"))
        try:
            attrs = self.clean(
                self.deserialize(request.body) if is_json else self.deserialize_form(request)
            )
        except ValueError as e:
            self.logger.info(
                "Bad request: %r (%s)", request.body if is_json else request.POST.lists(), e
            )
            return self.response(str(e), status=self.BAD_REQUEST)
        if self.pk in attrs:
            del attrs[self.pk]
        if self.has_uuid and not attrs.get("uuid"):
            attrs["uuid"] = uuid.uuid4()
        # Check for duplicates
        if self.unique_fields:
            q = {k: attrs[k] for k in self.unique_fields if k in attrs}
            if q:
                if self.queryset(request).filter(**q).first():
                    return self.response(status=self.CONFLICT)
        o = self.model()
        for k, v in attrs.items():
            if k != self.pk and "__" not in k:
                setattr(o, k, v)
        if request.FILES:
            # Save uploaded file
            try:
                self.set_file(request.FILES, o)
            except ValueError as e:
                return self.response({"status": False, "message": str(e)}, status=self.BAD_REQUEST)
        try:
            o.save()
        except ValidationError as e:
            return self.response({"status": False, "message": str(e)}, status=self.BAD_REQUEST)
        except NotUniqueError:
            return self.response(
                {"status": False, "message": "Duplicate Record (Already exists)"},
                status=self.BAD_REQUEST,
            )
        # Reread result
        o = self.model.objects.get(**{self.pk: o.pk})
        if request.is_extjs:
            r = {"status": True, "data": self.instance_to_dict(o)}
        else:
            r = self.instance_to_dict(o)
        return self.response(r, status=self.CREATED)

    @api.get(
        r"^(?P<id>[0-9a-f]{24}|\d+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/?$",
        access="read",
    )
    def api_read(self, request: HttpRequest, id):
        """
        Returns dict with object's fields and values
        """
        qs = self.queryset(request).filter(**{self.pk: id})
        if self.exclude_fields:
            qs = qs.exclude(*self.exclude_fields)
        o = qs.first()
        if not o:
            return HttpResponse("", status=self.NOT_FOUND)
        only = request.GET.get(self.only_param)
        if only:
            only = only.split(",")
        return self.response(self.instance_to_dict(o, fields=only), status=self.OK)

    @api.put(
        r"^(?P<id>[0-9a-f]{24}|\d+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/?$",
        access="update",
    )
    def api_update(self, request: HttpRequest, id):
        try:
            attrs = self.clean(self.deserialize(request.body))
        except ValueError as e:
            self.logger.info("Bad request: %r (%s)", request.body, e)
            return self.render_json(
                {"status": False, "message": str(e), "traceback": str(e)},
                status=self.BAD_REQUEST,
            )
        qs = self.queryset(request).filter(**{self.pk: id})
        if self.exclude_fields:
            qs = qs.exclude(*self.exclude_fields)
        o = qs.first()
        if not o:
            return HttpResponse("", status=self.NOT_FOUND)
        if self.has_uuid and not attrs.get("uuid") and not o.uuid:
            attrs["uuid"] = uuid.uuid4()
        # @todo: Check for duplicates
        for k in attrs:
            if not self.has_field_editable(k):
                continue
            if k != self.pk and "__" not in k:
                setattr(o, k, attrs[k])
        try:
            o.save()
        except (ValidationError, ValueError) as e:
            return self.response({"message": str(e)}, status=self.BAD_REQUEST)
        # Reread result
        o = self.model.objects.get(**{self.pk: id})
        if request.is_extjs:
            r = {"status": True, "data": self.instance_to_dict(o)}
        else:
            r = self.instance_to_dict(o)
        return self.response(r, status=self.OK)

    @api.delete(
        r"^(?P<id>[0-9a-f]{24}|\d+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/?$",
        access="delete",
    )
    def api_delete(self, request: HttpRequest, id):
        try:
            o = self.queryset(request).get(**{self.pk: id})
        except self.model.DoesNotExist:
            return HttpResponse("", status=self.NOT_FOUND)
        try:
            o.delete()
        except ValueError as e:
            return self.render_json(
                {"status": False, "message": f"ERROR: {e}"}, status=self.CONFLICT
            )
        return HttpResponse(status=self.DELETED)

    def _api_to_json(self, request, id):
        """
        Expose JSON collection item when available
        """
        o = self.get_object_or_404(self.model, id=id)
        return o.to_json()

    def _api_save_json(self, requiest, id):
        """
        Overwrite json
        """
        o = self.get_object_or_404(self.model, id=id)
        path = Path("collections", self.model._json_collection.name) / o.get_json_path()
        d = path.parent
        if d.name and not d.exists():
            d.mkdir(parents=True)
        with path.open("w") as fp:
            fp.write(o.to_json())
        return {"status": True}

    def _api_share_info(self, request, id) -> dict[str, Any]:
        """
        Additional information for JSON sharing process
        """
        o = self.get_object_or_404(self.model, id=id)
        path = Path("collections", self.model._json_collection.name) / o.get_json_path()
        coll_name = self.model._json_collection.name
        return {
            "path": str(path),
            "title": f"{coll_name}: {o!s}",
            "content": o.to_json(),
            "description": "",
        }

    def _bulk_field_is_builtin(self, data):
        """
        Apply is_builtin field
        """
        # Only installed when json_collection is set
        assert self.json_collection
        builtins = Collection.get_builtins(self.json_collection)
        for x in data:
            u = x.get("uuid")
            x["is_builtin"] = u and u in builtins
        return data

    @api.post(r"^actions/group_edit/$", access="update")
    def api_action_group_edit(self, request: HttpRequest):
        validator = DictParameter(
            attrs={"ids": ListOfParameter(element=DocumentParameter(self.model), convert=True)}
        )
        rv = self.deserialize(request.body)
        try:
            v = validator.clean(rv)
        except ValueError as e:
            self.logger.info("Bad request: %r (%s)", request.body, e)
            return self.render_json(
                {"status": False, "message": "Bad request", "traceback": str(e)},
                status=self.BAD_REQUEST,
            )
        objects = v["ids"]
        del v["ids"]
        try:
            v = self.clean(v)
        except ValueError as e:
            return self.render_json(
                {"status": False, "message": "Bad request", "traceback": str(e)},
                status=self.BAD_REQUEST,
            )
        for o in objects:
            for p in v:
                setattr(o, p, v[p])
            o.save()
        return f"{len(objects)} records has been updated"

    @staticmethod
    def _get_row_class(o: GetCssClass) -> str:
        return o.get_css_class() or ""
