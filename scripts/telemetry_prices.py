"""List prices for model calls, from one dated table (M30). Standard library only.

`price(model, usage)` returns `(cost_details, None)` or `(None, reason)`. Costs are dollars, keyed like the
record's `usageDetails`. They are list-price estimates, not what an account is billed.
"""

LONG_PROMPT = 100000  # tokens; a request with a longer prompt is priced from the model's "long" prices
US_ONLY_MULTIPLIER = 1.1  # usage.inference_geo == "us", per the pricing page


def _p(*prices):
    return dict(zip(("input", "cache_write_5m", "cache_write_1h", "cache_read", "output"), prices))


# Dollars per million tokens: input / 5m cache write / 1h cache write / cache read / output.
PRICES = {
    "date": "2026-12-24",
    "source": "https://platform.claude.com/docs/en/about-claude/pricing",
    "models": {
        "claude-opus-5-6": _p(4, 5, 8, 0.20, 20),
        "claude-opus-5-5": _p(4, 5, 8, 0.20, 20),
        "claude-opus-5": _p(5, 6.25, 10, 0.50, 25),
        "claude-sonnet-5-6": _p(2, 2.50, 4, 0.10, 10),
        "claude-sonnet-5-5": _p(2, 2.50, 4, 0.10, 10),
        "claude-haiku-5-5": dict(_p(0.10, 0.125, 0.20, 0.01, 0.50), long=_p(0.50, 0.625, 1, 0.05, 2.50)),
        "claude-fable-5-2": _p(8, 10, 16, 0.20, 40),
    },
}


def _count(usage, key):
    """A token count: absent counts as 0; anything but a non-negative number raises ValueError."""
    value = usage.get(key)
    if value is None:
        return 0
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
        raise ValueError(key)
    return value


def price(model, usage):
    rates = PRICES["models"].get(model) if isinstance(model, str) else None
    if rates is None:
        return None, "model not in price table"
    if not isinstance(usage, dict) or not usage:
        return None, "usage missing"
    if usage.get("speed") == "fast":
        return None, "fast mode has no listed price"
    try:
        tokens_in, tokens_out = _count(usage, "input_tokens"), _count(usage, "output_tokens")
        read, written = _count(usage, "cache_read_input_tokens"), _count(usage, "cache_creation_input_tokens")
        split = usage.get("cache_creation")
        split = split if isinstance(split, dict) else {}
        w5, w1 = _count(split, "ephemeral_5m_input_tokens"), _count(split, "ephemeral_1h_input_tokens")
    except ValueError:
        return None, "usage has an odd value"
    w5 += max(written - w5 - w1, 0)  # whatever the breakdown does not account for counts as 5m
    if "long" in rates and tokens_in + read + w5 + w1 > LONG_PROMPT:
        rates = rates["long"]
    scale = (US_ONLY_MULTIPLIER if usage.get("inference_geo") == "us" else 1) / 1e6
    details = {"input": tokens_in * rates["input"] * scale, "output": tokens_out * rates["output"] * scale,
               "cache_read_input_tokens": read * rates["cache_read"] * scale,
               "cache_creation_input_tokens": (w5 * rates["cache_write_5m"] + w1 * rates["cache_write_1h"]) * scale}
    details["total"] = sum(details.values())
    return details, None
