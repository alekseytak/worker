"""Discrete event labels for the proposed bench pilot, not a physical model."""
from collections.abc import Sequence
from enum import StrEnum
from math import isfinite


class Label(StrEnum):
    TRANSITION = '1'
    NO_TRANSITION = '0'
    INVALID = 'INVALID'


def classify(before: Sequence[float], after: Sequence[float]) -> Label:
    """Use V_out/V_ref at 1 kHz on a contiguous, aligned sample grid."""
    if len(before) != 20 or len(after) != 100:
        return Label.INVALID
    if not all(isfinite(v) and v <= 0.2 for v in before):
        return Label.INVALID
    if not all(map(isfinite, after)):
        return Label.INVALID
    run = 0
    for voltage in after:
        run = run + 1 if voltage >= 0.8 else 0
        if run == 10:
            return Label.TRANSITION
    return Label.NO_TRANSITION
