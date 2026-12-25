# ---------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
from mongoengine.document import Document
from mongoengine.fields import StringField

# NOC modules
from noc.core.model.decorator import on_delete_check
from noc.core.model.mixins.by_id.document import DocumentByIdMixin
from noc.core.model.mixins.model_id.base import ModelIdMixin


@on_delete_check(
    check=[
        ("inv.Interface", "coverage"),
        ("inv.CoveredBuilding", "coverage"),
        ("inv.CoveredObject", "coverage"),
    ]
)
class Coverage(ModelIdMixin, DocumentByIdMixin, Document):
    meta = {"collection": "coverage", "strict": False, "auto_create_index": False}
    _model_id = "inv.Coverage"
    # Subscriber name
    name = StringField(unique=True, required=True)
    # Arbitrary description
    description = StringField(required=False)

    def __str__(self) -> str:
        return self.name

    def get_interfaces(self, technology=None):
        """
        Returns list of interfaces providing coverage.
        Coverage can be limited to particular technology
        """
        from .interface import Interface

        q = Interface.objects.filter(coverage=self.id)
        if technology:
            q = q.filter(technologies=technology)
        return list(q)

    @classmethod
    def coverage_for_object(cls, object):
        """
        Returns list of coverages for inventory object
        """
        from .coveredobject import CoveredObject

        if hasattr(object, "id"):
            object = object.id
        r = [
            (co.coverage, co.preference)
            for co in CoveredObject.objects.filter(object=object)
            if co.preference
        ]
        if r:
            return [x[0] for x in sorted(r, key=lambda y: -y[1]) if x[1]]
        if object.container:
            return cls.coverage_for_object(object.container)
        return []

    @classmethod
    def coverage_for_building(cls, building, entrance=None):
        """
        Returns list of coverages for building
        """
        from .coveredbuilding import CoveredBuilding

        if hasattr(building, "id"):
            building = building.id
        # Get building coverage
        c = {}
        for cb in CoveredBuilding.objects.filter(building=building, entrace__exists=False):
            c[cb.coverage] = cb.preference
        # Apply entrance coverage
        if entrance:
            for cb in CoveredBuilding.objects.filter(building=building, entrance=entrance):
                c[cb.coverage] = cb.preference
        return [x[0] for x in sorted(c.items(), key=lambda y: -y[1]) if x[1]]
