# ---------------------------------------------------------------------
# Crossing
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Python modules
from typing import Any

# Third-party modules
from mongoengine.document import EmbeddedDocument
from mongoengine.errors import ValidationError
from mongoengine.fields import (
    FloatField,
    ListField,
    StringField,
)

# NOC modules
from noc.core.discriminator import discriminator


class Crossing(EmbeddedDocument):
    """
    Dynamic/Static crossing.

    Attributes:
        input: Input slot name.
        input_discriminator: Input filter.
        output: Output slot name.
        output_discriminator: When not-empty, input to output mapping.
        gain_db: When non-empty, signal gain in dB.
        modes: List of modes for which crossing is applicable.
    """

    _meta = {"strict": False, "auto_create_index": False}
    input = StringField(required=True)
    input_discriminator = StringField(required=False)
    output = StringField(required=True)
    output_discriminator = StringField(required=False)
    gain_db = FloatField(required=False)
    modes = ListField(StringField(), required=False)

    def __str__(self) -> str:
        r = [self.input]
        if self.input_discriminator:
            r.append(f": {self.input_discriminator}")
        r += [" -> ", self.output]
        if self.output_discriminator:
            r.append(f": {self.output_discriminator}")
        if self.modes:
            r += f" ({', '.join(m for m in self.modes)})"
        return "".join(r)

    def update_params(self, input_discriminator: str, output_discriminator: str, gain_db) -> None:
        if self.input_discriminator != input_discriminator:
            self.input_discriminator = input_discriminator
        if self.output_discriminator != output_discriminator:
            self.output_discriminator = output_discriminator
        if self.gain_db != gain_db:
            self.gain_db = gain_db
        self.clean()

    def clean(self) -> None:
        if self.input_discriminator:
            try:
                discriminator(self.input_discriminator)
            except ValueError as e:
                msg = f"Invalid input_discriminator: {e}"
                raise ValidationError(msg) from e
        if self.output_discriminator:
            try:
                discriminator(self.output_discriminator)
            except ValueError as e:
                msg = f"Invalid output_discriminator: {e}"
                raise ValidationError(msg) from e
        super().clean()

    @property
    def json_data(self) -> dict[str, Any]:
        r: dict[str, Any] = {
            "input": self.input,
            "output": self.output,
        }
        if self.input_discriminator:
            r["input_discriminator"] = self.input_discriminator
        if self.output_discriminator:
            r["output_discriminator"] = self.output_discriminator
        if self.gain_db:
            r["gain_db"] = self.gain_db
        if self.modes:
            r["modes"] = self.modes
        return r
