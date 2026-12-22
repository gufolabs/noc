# ---------------------------------------------------------------------
# ActivationConfig
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.fields import (
    DictField,
    IntField,
    StringField,
)


class ActivationConfig(EmbeddedDocument):
    window_function = StringField(
        choices=["percentile", "nth", "expdecay", "sumstep", "mean"], default=None
    )
    # Tick, Seconds
    window_type = StringField(choices=["tick", "seconds"], default="tick")
    window_config = DictField()
    min_window = IntField(default=1)
    max_window = IntField(default=1)
    activation_function = StringField(choices=["relu", "logistic", "indicator", "softplus"])
    activation_config = DictField()

    @property
    def json_data(self) -> dict[str, Any]:
        r = {}
        if self.window_function:
            r.update(
                {
                    "window_function": self.window_function,
                    "window_type": self.window_type,
                    "window_config": self.window_config,
                    "min_window": self.min_window,
                    "max_window": self.max_window,
                }
            )
        if self.activation_function:
            r.update(
                {
                    "activation_function": self.activation_function,
                    "activation_config": self.activation_config,
                }
            )
        return r
