"""Pydantic models for BP readings."""
from __future__ import annotations

import re
from typing import Optional

from pydantic import BaseModel, field_validator


class BPReading(BaseModel):
    """A single blood pressure reading."""
    systolic: int
    diastolic: int
    pulse: int
    note: Optional[str] = None

    @field_validator("systolic", "diastolic", "pulse")
    @classmethod
    def check_range(cls, v: int) -> int:
        if v < 1 or v > 300:
            raise ValueError(f"Value {v} out of reasonable range (1-300)")
        return v


class BPInput(BaseModel):
    """Raw input — can be structured or a text string like '120/80 72'."""
    text: Optional[str] = None
    systolic: Optional[int] = None
    diastolic: Optional[int] = None
    pulse: Optional[int] = None
    note: Optional[str] = None

    def parse(self) -> BPReading:
        """Parse input into a structured reading."""
        if self.systolic and self.diastolic and self.pulse:
            return BPReading(
                systolic=self.systolic,
                diastolic=self.diastolic,
                pulse=self.pulse,
                note=self.note,
            )
        if not self.text:
            raise ValueError("Must provide either text or systolic/diastolic/pulse")
        return _parse_text(self.text)


def _parse_text(text: str) -> BPReading:
    """Parse formats like:
        120/80 72
        120/80 pulse 72
        120/80 pulse 72 after walking
        bp 120/80 72 note text here
    """
    text = text.strip()
    # Strip optional "bp" prefix
    text = re.sub(r"^(bp)\s+", "", text, flags=re.IGNORECASE)

    # Match the BP reading: NNN/NNN
    bp_match = re.search(r"(\d{2,3})\s*/\s*(\d{2,3})", text)
    if not bp_match:
        raise ValueError(f"Could not find BP reading (NNN/NNN) in: {text}")

    systolic = int(bp_match.group(1))
    diastolic = int(bp_match.group(2))

    # Everything after the BP reading
    rest = text[bp_match.end():].strip()

    # Try to find pulse — "pulse 72" or just a bare number
    pulse_match = re.search(r"(?:pulse\s+)?(\d{2,3})", rest, re.IGNORECASE)
    if not pulse_match:
        raise ValueError(f"Could not find pulse in: {rest}")

    pulse = int(pulse_match.group(1))

    # Note is anything after the pulse
    note_rest = rest[pulse_match.end():].strip()
    # Strip leading punctuation/whitespace
    note = re.sub(r"^[\s,\-:]+", "", note_rest) or None

    return BPReading(
        systolic=systolic,
        diastolic=diastolic,
        pulse=pulse,
        note=note,
    )
