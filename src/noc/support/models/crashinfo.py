# ---------------------------------------------------------------------
# Crashinfo
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
import logging
import uuid
from pathlib import Path

# Third-party modules
import dateutil.parser
import mongoengine.signals
import orjson
from mongoengine.document import Document
from mongoengine.fields import DateTimeField, StringField, UUIDField

# NOC modules
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.support.cp import CPClient

logger = logging.getLogger(__name__)


class Crashinfo(ModelIdMixin, Document):
    meta = {
        "collection": "crashinfo",
        "strict": False,
        "auto_create_index": False,
        "indexes": [("status", "timestamp")],
    }
    _model_id = "support.Crashinfo"
    uuid = UUIDField(primary_key=True)
    timestamp = DateTimeField(required=True)
    status = StringField(
        choices=[
            ("N", "New"),
            ("r", "Reporting"),
            ("R", "Reported"),
            ("X", "Rejected"),
            ("f", "Fix ready"),
            ("F", "Fixed"),
        ],
        default="N",
    )
    process = StringField()
    branch = StringField()
    tip = StringField()
    comment = StringField()
    priority = StringField(
        choices=[("I", "Info"), ("L", "Low"), ("M", "Medium"), ("H", "High"), ("C", "Critical")],
        default="I",
    )
    # @todo: comment

    NEW_ROOT = "local/cp/crashinfo/new"

    def __str__(self) -> str:
        return str(self.uuid)

    @classmethod
    def scan(cls) -> None:
        """
        Scan cls.NEW_ROOT for new crashinfos
        """
        for f in Path(cls.NEW_ROOT).iterdir():
            if not f.name.endswith(".json"):
                continue
            try:
                u = uuid.UUID(f.name[:-5])
            except ValueError:
                continue  # Badly formed UUID
            if Crashinfo.objects.filter(uuid=u).count():
                continue  # Known
            logger.info("New crashinfo found: %s", u)
            try:
                with f.open() as fh:
                    ci = orjson.loads(fh.read())
            except (OSError, ValueError) as why:
                logger.error("Unable to load and decode crashinfo %s: %s", u, why)
                continue
            c = Crashinfo(
                uuid=u,
                timestamp=dateutil.parser.parse(ci["ts"]),
                process=ci["process"],
                branch=ci.get("branch"),
                tip=ci.get("tip"),
                status="N",
            )
            c.save()

    @property
    def json_path(self) -> Path:
        return Path(self.NEW_ROOT) / f"{self.uuid}.json"

    @property
    def json(self):
        path = self.json_path
        if path.exists():
            try:
                with path.open() as f:
                    return orjson.loads(f.read())
            except (OSError, ValueError) as why:
                logger.error("Unable to load and decode crashinfo %s: %s", self.uuid, why)
        return None

    @property
    def traceback(self):
        json = self.json
        if json:
            return json.get("traceback")
        return None

    @classmethod
    def on_delete(cls, sender, document, **kwargs) -> None:
        path = document.json_path
        if path.exists():
            logger.debug("Removing file %s", path)
            try:
                path.unlink()
            except OSError as why:
                logger.error("Cannot remove file %s: %s", path, why)

    def report(self) -> None:
        logger.info("Reporting crashinfo %s", self.uuid)
        if self.status not in ("N", "r"):
            msg = "Cannot share not-new crashinfo"
            raise CPClient.Error(msg)
        cp = CPClient()
        if not cp.has_system():
            msg = "System is not registred"
            raise CPClient.Error(msg)
        ci = self.json
        ci["comment"] = self.comment
        ci["priority"] = self.priority
        cp.report_crashinfo(ci)
        self.status = "R"
        self.save()


mongoengine.signals.pre_delete.connect(Crashinfo.on_delete, sender=Crashinfo)
