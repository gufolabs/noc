# ----------------------------------------------------------------------
# Django tuck-up panting for models
# ----------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ----------------------------------------------------------------------

# Python modules
from types import ModuleType
from typing import Any, cast

# Third-party modules
from django.apps import apps
from django.apps.config import AppConfig
from django.core.exceptions import MultipleObjectsReturned, ObjectDoesNotExist
from django.db.models.base import Model, ModelBase
from django.db.models.manager import Manager


class NOCModelBase(ModelBase):
    def __new__(
        mcs: type[NOCModelBase],
        name: str,
        bases: tuple[type[Any], ...],
        attrs: dict[str, Any],
    ) -> type[NOCModel]:  # type: ignore[return-value]
        is_base = name == "NOCModel"
        # Initialize app registry to avoid calling django.setup()
        mcs.make_smoothie()
        if is_base:
            # ModelBase must accept empty bases for NOCModel itself
            # to bypass base class check
            bases = tuple(base for base in bases if base != Model)
        else:
            # NOCModel base class must be replaced to django's Model
            bases = tuple(base if base != NOCModel else Model for base in bases)
        m = cast(
            "type[NOCModel]",  # type: ignore[return-value]
            super().__new__(mcs, name, bases, attrs),
        )
        # Perform pants tucking: Fake up django's app registry population
        # to shut up their stupid checks.
        # NB: Every hipster may be misused
        if not is_base:
            mcs.tuck_up_pants(m)
        # Exclude non-update fields
        if hasattr(m, "_non_update_fields"):
            m._allow_update_fields = tuple(
                field.name
                for field in m._meta.fields
                if field.name not in m._ignore_on_save and not field.primary_key
            )
        return m

    @classmethod
    def make_smoothie(mcs) -> None:
        # Fake up registry ready flag
        apps.apps_ready = True
        apps.models_ready = True
        apps.ready = True
        apps.clear_cache()

    @classmethod
    def tuck_up_pants(mcs, kls):
        """
        implicit initialization of django models registry.
        Returns:
            Result of implicit initialization of django models registry.
        """
        label = kls._meta.app_label
        app_name = f"noc.{label}"
        # Fake up apps.populate
        app_config = apps.app_configs.get(label)
        if not app_config:
            try:
                app_config = AppConfig.create(app_name)
            except ModuleNotFoundError:
                # Apps whose packages were removed after the models
                # flattening have no importable module; build the app
                # config around a stub module instead.
                # NOC modules
                import noc  # noqa: PLC0415 - avoid a circular import

                stub_module = ModuleType(app_name)
                # Give the stub a filesystem location so that
                # AppConfig.path resolves to the noc package root.
                stub_module.__file__ = noc.__file__
                app_config = AppConfig(app_name, stub_module)
            app_config.apps = apps  # Hipsters have many pants now. Tuck up default pants
            app_config.models = {}
            apps.app_configs[label] = app_config
        # Fake app AppConfig.import_models
        app_config.models = apps.all_models[label]
        # Tests should check all models has tucked pants
        kls._tucked_pants = True
        return kls


class NOCModel(Model, metaclass=NOCModelBase):
    # NOC patch: class-level manager, added by ModelBase at runtime.
    objects: Manager
    # Django adds an implicit AutoField primary key at class-creation time.
    # Annotate it so the type checker resolves id as int instead of the
    # AutoField class.
    id: int
    # NOC patch: ModelBase adds per-model exception classes at
    # class-creation time. Annotate them so the type checker resolves
    # Model.DoesNotExist instead of reporting missing attributes.
    DoesNotExist: type[ObjectDoesNotExist]
    MultipleObjectsReturned: type[MultipleObjectsReturned]
    # NOC patch: ModelBase adds the _meta options instance at
    # class-creation time. django.db.models.options.Options is untyped.
    _meta: Any
