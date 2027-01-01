# ---------------------------------------------------------------------
# PhoneRange model
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Future imports
from __future__ import annotations

# Python modules
import logging
from collections.abc import Iterator
from threading import Lock
from typing import cast

# Third-party modules
import cachetools
from bson import ObjectId
from mongoengine.document import Document
from mongoengine.errors import ValidationError
from mongoengine.fields import BooleanField, ListField, ObjectIdField, StringField
from mongoengine.queryset import Q

# NOC modules
from noc.core.defer import defer
from noc.core.hash import hash_int
from noc.core.model.decorator import on_delete, on_delete_check, on_save
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin
from noc.core.mongo.fields import ForeignKeyField, PlainReferenceField
from noc.core.resourcegroup.decorator import resourcegroup
from noc.core.text import clean_number
from noc.core.wf.decorator import workflow

from .administrativedomain import AdministrativeDomain
from .dialplan import DialPlan
from .numbercategory import NumberCategory
from .phonerangeprofile import PhoneRangeProfile
from .project import Project
from .state import State
from .supplier import Supplier

logger = logging.getLogger(__name__)
id_lock = Lock()
_path_cache = cachetools.TTLCache(maxsize=100, ttl=60)


@on_save
@resourcegroup
@workflow
@on_delete
@on_delete_check(check=[("phone.PhoneNumber", "phone_range"), ("phone.PhoneRange", "parent")])
class PhoneRange(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {
        "collection": "phoneranges",
        "strict": False,
        "auto_create_index": False,
        "indexes": [
            "parent",
            "static_service_groups",
            "effective_service_groups",
            "static_client_groups",
            "effective_client_groups",
        ],
    }
    _model_id = "phone.PhoneRange"

    name = StringField()
    description = StringField()
    profile: PhoneRangeProfile = PlainReferenceField(PhoneRangeProfile, required=True)
    state: State | None = PlainReferenceField(State)
    dialplan: DialPlan = PlainReferenceField(DialPlan, required=True)
    parent: PhoneRange | None = PlainReferenceField("self")
    from_number = StringField()
    to_number = StringField()
    supplier: Supplier | None = PlainReferenceField(Supplier)
    project: Project | None = ForeignKeyField(Project)
    administrative_domain: AdministrativeDomain | None = ForeignKeyField(AdministrativeDomain)
    to_allocate_numbers = BooleanField()
    # Resource groups
    static_service_groups = ListField(ObjectIdField())
    effective_service_groups = ListField(ObjectIdField())
    static_client_groups = ListField(ObjectIdField())
    effective_client_groups = ListField(ObjectIdField())

    def __str__(self) -> str:
        return str(self.name)

    @cachetools.cached(_path_cache, key=lambda x: str(x.id), lock=id_lock)
    def get_path(self) -> list[ObjectId]:
        """
        Returns list of parent range ids
        """
        if self.parent:
            return [*self.parent.get_path(), cast("ObjectId", self.id)]
        return [cast("ObjectId", self.id)]

    @classmethod
    def get_closest_range(
        cls, dialplan, from_number, to_number=None, exclude_range=None
    ) -> PhoneRange | None:
        """
        Find closest range enclosing given range
        Returns:
            Phone range or None
        """
        to_number = to_number or from_number
        if to_number < from_number:
            from_number, to_number = to_number, from_number
        q = {"dialplan": dialplan.id, "from_number__lte": from_number, "to_number__gte": to_number}
        if exclude_range:
            q["id__ne"] = exclude_range.id
        return PhoneRange.objects.filter(**q).order_by("-from_number", "to_number").first()

    def clean(self) -> None:
        self.from_number = clean_number(self.from_number or "")
        if not self.from_number:
            msg = "Empty from_number"
            raise ValidationError(msg)
        self.to_number = clean_number(self.to_number or "")
        if not self.to_number:
            msg = "Empty to_number"
            raise ValidationError(msg)
        if self.to_number < self.from_number:
            self.from_number, self.to_number = self.to_number, self.from_number
        super().clean()
        # Check overlapped ranges
        q = Q(dialplan=self.dialplan.id) & (
            Q(
                from_number__gt=self.from_number,
                from_number__lte=self.to_number,
                to_number__gt=self.to_number,
            )
            | Q(
                to_number__lt=self.to_number,
                from_number__lt=self.from_number,
                to_number__gte=self.from_number,
            )
            | Q(from_number=self.from_number, to_number=self.to_number)
        )
        if self.id:
            q &= Q(id__ne=self.id)
        rr = PhoneRange.objects.filter(q).first()
        if rr:
            msg = f"Overlapped ranges: {rr.from_number} - {rr.to_number} ({rr.name})"
            raise ValidationError(msg)
        q = {
            "dialplan": self.dialplan,
            "from_number": self.from_number,
            "to_number": self.to_number,
        }
        if self.id:
            q["exclude_range"] = self
        self.parent = PhoneRange.get_closest_range(**q)

    def on_save(self) -> None:
        from .phonenumber import PhoneNumber

        # Borrow own phone numbers from parent
        if self.parent:
            for n in PhoneNumber.objects.filter(
                phone_range=self.parent.id, number__gte=self.from_number, number__lte=self.to_number
            ):
                n.phone_range = self
                n.save()
        # Allocate numbers when necessary
        if self.to_allocate_numbers:
            defer(
                "noc.models.phonerange.allocate_numbers",
                key=hash_int(self.id),
                range_id=str(self.id),
            )
        # Reparent nested ranges
        for r in PhoneRange.objects.filter(
            dialplan=self.dialplan,
            from_number__gte=self.from_number,
            from_number__lte=self.to_number,
            to_number__lte=self.to_number,
            id__ne=self.id,
        ):
            r.save()

    def on_delete(self) -> None:
        # Move nested phone numbers to parent
        from .phonenumber import PhoneNumber

        for n in PhoneNumber.objects.filter(phone_range=self.id):
            n.phone_range = self.parent
            n.save()
        # Move nested ranges to parent
        for r in PhoneRange.objects.filter(parent=self.id):
            r.parent = self.parent
            r.save()

    @property
    def has_children(self) -> bool:
        return bool(PhoneRange.objects.filter(parent=self.id).first())

    @property
    def total_numbers(self) -> int:
        """
        Total phone numbers in range
        """
        if not self.to_number or not self.from_number:
            return 0
        return int(self.to_number) - int(self.from_number) + 1

    def iter_numbers(self) -> Iterator[str]:
        if not self.to_number or not self.from_number:
            return
        for n in range(int(self.from_number), int(self.to_number) + 1):
            yield str(n)

    def allocate_numbers(self) -> None:
        from .phonenumber import PhoneNumber

        # Alreacy created numbers
        existing_numbers = set(
            PhoneNumber.objects.filter(
                dialplan=self.dialplan.id, number__gte=self.from_number, number__lte=self.to_number
            ).values_list("number")
        )
        # Nested ranges
        nrxc = [
            f"(x >= '{r.from_number}' and x <= '{r.to_number}')"
            for r in PhoneRange.objects.filter(parent=self.id)
        ]
        if nrxc:
            nrx = compile(" or ".join(nrxc), "<string>", "eval")
        else:
            nrx = None
        cat_rules = [cr for cr in NumberCategory.get_rules() if cr[0] == self.dialplan]
        # Create numbers
        for number in self.iter_numbers():
            if number in existing_numbers:
                continue
            if nrx and eval(nrx, {"x": number}):
                continue
            category = None
            for dp, rx_mask, c in cat_rules:
                if rx_mask.search(number):
                    category = c
                    break
            logger.info("[%s] Create number %s in category %s", self.name, number, category)
            n = PhoneNumber(
                dialplan=self.dialplan,
                number=number,
                category=category,
                profile=self.profile.default_number_profile,
            )
            n.save()

    def get_css_class(self) -> str | None:
        return self.profile.get_css_class() if self.profile else None


def allocate_numbers(range_id) -> None:
    range = PhoneRange.get_by_id(range_id)
    if not range:
        return
    range.allocate_numbers()
