"""The structured effects of GIFT-Eval-CTX, as a text.

GIFT-Eval-CTX describes the future of an instance with ``macro`` (trend
segments, seasonality, range of levels) and ``micro`` effects (excursions,
mean shifts, seasonal changes), levels in percent of the range of the history.
:func:`effects_text` writes them as the reference prompt does and
:func:`parse_effects` reads them back.
"""

import json

import numpy as np

HEADER = "Structured effects (describing future behavior):\n"


def effects_text(macro, micro, history, context="macro_micro"):
    """The structured effects of an instance, as the reference prompt words them.

    Parameters
    ----------
    macro, micro : str
        The JSON strings of the instance.
    history : np.ndarray (T,)
        Its history, possibly with NaN.
    context : str
        ``"macro_micro"`` or ``"macro"``.
    """
    effects = {"macro": json.loads(macro)}
    if context == "macro_micro":
        effects["micro"] = json.loads(micro)
    text = HEADER + json.dumps(effects, indent=2)

    bounds = effects["macro"].get("level_range")
    finite = history[np.isfinite(history)]
    if bounds is not None and len(finite):
        low, span = float(finite.min()), float(finite.max() - finite.min())
        raw_low, raw_high = (low + v / 100 * span for v in bounds)
        text += (
            "\n\nThe macro level_range corresponds to the inclusive raw-value "
            f"range [{raw_low:.10g}, {raw_high:.10g}] over the forecast horizon."
        )
    return text


def parse_effects(text):
    """The ``{"macro": ..., "micro": ...}`` dict of an :func:`effects_text`, or
    None for any other text."""
    if not text.startswith(HEADER):
        return None
    effects, _ = json.JSONDecoder().raw_decode(text[len(HEADER) :])
    return effects
