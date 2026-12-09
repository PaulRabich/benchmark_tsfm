"""The GIFT-Eval-CTX effects as text."""

import json

import numpy as np

from benchmark_utils.gift_eval_ctx import effects_text, parse_effects

# Range 100 from 0, so levels in percent are values.
HISTORY = np.concatenate([np.linspace(0.0, 100.0, 88), np.full(12, 50.0)])


def test_text_round_trip():
    macro = json.dumps({"trend": [], "seasonality": None, "level_range": [10, 150]})
    shift = dict(family="mean_shift", subtype=None, direction="up")
    events = json.dumps([shift | dict(start=3, end=9, intensity=120.0)])
    text = effects_text(macro, events, HISTORY)
    assert "raw-value range [10, 150]" in text
    assert parse_effects(text) == {
        "macro": json.loads(macro),
        "micro": json.loads(events),
    }
    assert "micro" not in parse_effects(effects_text(macro, events, HISTORY, "macro"))
    assert parse_effects("Gasoline prices rose to $3.19.") is None
