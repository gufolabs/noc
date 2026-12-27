# ---------------------------------------------------------------------
# Report model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports

# Python modules
from collections import defaultdict
from threading import Lock
from typing import Any

# Third-party modules
import cachetools
from mongoengine.document import Document
from mongoengine.fields import (
    BooleanField,
    DictField,
    EmbeddedDocumentListField,
    MapField,
    StringField,
    UUIDField,
)

# NOC modules
from noc.core.collection.config import CollectionConfig
from noc.core.datasources.base import data_source_loader
from noc.core.model.mixins.by_code.document import DocumentByCodeMixin
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.by_name.document import DocumentByNameMixin
from noc.core.model.mixins.collection import CollectionMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.prettyjson import to_json
from noc.core.reporter.types import (
    ROOT_BAND,
    BandCondition,
    Parameter,
    ReportBand,
    ReportConfig,
    ReportQuery,
)
from noc.core.reporter.types import (
    BandFormat as BandFormatCfg,
)
from noc.core.reporter.types import (
    Template as TemplateCfg,
)

from .partials.band import Band  # noqa: F401
from .partials.bandformat import BandFormat  # noqa: F401
from .partials.paramconditionvalue import ParamConditionValue  # noqa: F401
from .partials.permission import Permission  # noqa: F401
from .partials.query import Query  # noqa: F401
from .partials.reportparam import ReportParam  # noqa: F401
from .partials.template import Template  # noqa: F401

perm_lock = Lock()


class Report(
    ModelIdMixin,
    DocumentByNameMixin,
    DocumentByCodeMixin,
    DocumentByIdMixin,
    CollectionMixin,
    Document,
):
    meta = {
        "collection": "reports",
        "strict": False,
        "auto_create_index": False,
    }
    _model_id = "main.Report"

    _json_collection = CollectionConfig(
        name="main.reports",
        unique_fields=["name"],
    )

    # Report name
    name = StringField(required=True, unique=True)
    category = StringField()
    uuid = UUIDField(binary=True)
    description = StringField(required=False)
    report_format = StringField()
    code = StringField()  # Optional code for REST access
    hide = BooleanField()  # Hide from ReportMenu
    title = StringField()  # Menu Title
    report_source = StringField()
    is_system = BooleanField(default=False)  # Report Is System Based
    allow_rest = BooleanField(default=False)  # Available report data from REST API
    time_params = StringField(
        choices=[
            ("N", "Nothing"),
            ("D", "Date Interval"),
            ("T", "Time Interval"),
            ("A", "Date Interval with Align"),
        ],
        default="N",
    )
    parameters = EmbeddedDocumentListField(ReportParam)
    templates = EmbeddedDocumentListField(Template)
    bands = EmbeddedDocumentListField(Band)
    bands_format = EmbeddedDocumentListField(BandFormat)
    permissions = EmbeddedDocumentListField(Permission)
    localization = MapField(DictField())

    _effective_perm_cache = cachetools.TTLCache(maxsize=100, ttl=60)

    def __str__(self) -> str:
        return self.name

    def get_localization(self, field: str, lang: str | None = None):
        # NOC modules
        from noc.config import config

        lang = lang or config.language.value
        if field in self.localization:
            return self.localization[field].get(lang)

    @property
    def json_data(self) -> dict[str, Any]:
        r = {
            "name": self.name,
            "$collection": self._json_collection.name,
            "uuid": self.uuid,
            "description": self.description,
            "code": self.code,
            "hide": self.hide,
            "time_params": self.time_params,
            "title": self.title,
        }
        if self.category:
            r["category"] = self.category
        if self.report_source:
            r["report_source"] = self.report_source
        if self.localization:
            r["localization"] = dict(self.localization.items())
        if self.parameters:
            r["parameters"] = [p.json_data for p in self.parameters]
        if self.templates:
            r["templates"] = [p.json_data for p in self.templates]
        if self.bands:
            r["bands"] = [p.json_data for p in self.bands]
        if self.bands_format:
            r["bands_format"] = [p.json_data for p in self.bands_format]
        return r

    def to_json(self) -> str:
        return to_json(
            self.json_data,
            order=[
                "name",
                "$collection",
                "uuid",
                "title",
                "description",
            ],
        )

    def get_param_by_name(self, param_name: str) -> ReportParam | None:
        return next(
            (p for p in self.parameters if p.name == param_name),
            None,
        )

    @property
    def config(self) -> ReportConfig:
        return self.get_config()

    def get_config(self, pref_lang: str | None = None) -> ReportConfig:
        params = [
            Parameter(
                name=p.name,
                alias=p.label,
                type=p.type,
                required=p.required,
                default_value=p.default,
                model_id=p.model_id,
            )
            for p in self.parameters
        ]
        b_format_cfg = {}
        for bf in self.bands_format:
            columns = []
            for cf in bf.column_format:
                *_, cf_name = cf["name"].rsplit(".", 1)
                cf["title"] = (
                    self.get_localization(f"columns.{cf_name}", lang=pref_lang) or cf["title"]
                )
                columns.append(cf)
            b_format_cfg[bf.name] = BandFormatCfg(
                **{"title_template": bf.title_template, "columns": columns}
            )
        templates = {}
        for t in self.templates:
            templates[t.code] = TemplateCfg(
                code=t.code,
                output_type=t.output_type,
                formatter=t.handler,
                output_name_pattern=t.output_name_pattern,
                bands_format=b_format_cfg,
            )
        if self.report_source:
            return ReportConfig(
                name=self.name,
                bands=[ReportBand(name="Root", source=self.report_source)],
                templates={
                    "DEFAULT": TemplateCfg(
                        code="DEFAULT",
                        output_type="html",
                        formatter="simplereport",
                        output_name_pattern="report1",
                        bands_format={},
                    )
                },
                parameters=params,
            )

        bands = {ROOT_BAND: ReportBand(name=ROOT_BAND, children=[])}
        for b in self.bands:
            if b.name in bands:
                bands[b.name].queries = [
                    ReportQuery(name=b.name, datasource=q.datasource, query=q.ds_query)
                    for q in b.queries
                ]
            else:
                bands[b.name] = ReportBand(
                    name=b.name,
                    queries=[
                        ReportQuery(name=b.name, datasource=q.datasource, query=q.ds_query)
                        for q in b.queries
                    ],
                    conditions=(
                        [BandCondition(param=b.condition_param, value=b.condition_value)]
                        if b.condition_param
                        else None
                    ),
                )
            if b.name != ROOT_BAND:
                parent = b.parent or ROOT_BAND
                bands[b.name].parent = bands[parent].name
                # bands[parent].children += [bands[b.name]]

        return ReportConfig(
            name=self.name,
            bands=list(bands.values()),
            templates=templates,
            parameters=params,
            align_end_date_param=self.time_params == "A",
        )

    def _get_band_by_condition(self, condition_value: str) -> Band | None:
        return next(
            (b for b in self.bands if b.condition_value == condition_value),
            None,
        )

    def _get_bandformat_by_condition(self, condition_value: str) -> BandFormat | None:
        band = self._get_band_by_condition(condition_value)
        if band is None:
            return None
        return next(
            (bf for bf in self.bands_format if bf.name == band.name),
            None,
        )

    def get_bandformat(self, condition_value: str | None = None) -> BandFormat | None:
        if not self.bands_format:
            return None
        if condition_value:
            return self._get_bandformat_by_condition(condition_value)
        # without condition (by default) method returns first (!) band_format
        return self.bands_format[0]

    def get_root_band_ds_columns(self) -> dict[str, list[str]]:
        r = defaultdict(list)
        root_band = None
        for b in self.bands:
            if b.is_root:
                root_band = b
                break
        if root_band:
            for num, q in enumerate(root_band.queries):
                if not q.datasource:
                    continue
                ds = data_source_loader.get(q.datasource)
                if ds is None:
                    continue
                r[q.datasource] = [f.name for f in ds.iter_ds_fields()]
                if num == 0:
                    # default
                    r[""] = [f.name for f in ds.iter_ds_fields()]
        return r

    def get_root_datasource(self):
        for b in self.bands:
            if b.is_root and b.queries and b.queries[0].datasource:
                return data_source_loader.get(b.queries[0].datasource)
        return None

    @classmethod
    @cachetools.cached(_effective_perm_cache, lock=perm_lock)
    def get_effective_permissions(cls, user) -> set[str]:
        """
        Returns a set of effective user permissions,
        counting group and implied ones
        """
        if user.is_superuser:
            return {str(rid) for rid in Report.objects.scalar("id")}
        perms = set()
        for rid in Report.objects.filter(
            permissions__user=user.id,
            permissions__launch=True,
        ).scalar("id"):
            perms.add(str(rid))
        for rid in Report.objects.filter(
            permissions__group__in=list(user.groups.all().values_list("id", flat=True)),
            permissions__launch=True,
        ).scalar("id"):
            perms.add(str(rid))
        return perms
