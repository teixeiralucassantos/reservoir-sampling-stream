"""Reservoir sampling (Algorithm R), built from scratch: picks a
uniform random sample of a fixed size k from a stream of unknown
or unbounded length, in a single pass, using only O(k) memory -
without ever knowing the stream's total length in advance."""

from __future__ import annotations

import random
from typing import Iterable, TypeVar

__all__ = ["ReservoirSamplingError", "sample_stream"]

T = TypeVar("T")


class ReservoirSamplingError(ValueError):
    pass


def sample_stream(
    stream: Iterable[T],
    k: int,
    rng: random.Random | None = None,
) -> list[T]:
    """Returns a uniform random sample of `k` items from `stream`,
    visiting every item exactly once and never needing to know the
    stream's length ahead of time.

    The first `k` items always go straight into the reservoir. Each
    item after that, the i-th (1-indexed) item seen, replaces a
    uniformly random slot in the reservoir with probability k/i -
    and if it is replaced, it's chosen uniformly among the k slots.
    A short inductive argument confirms this keeps every item seen
    so far equally likely to end up in the final reservoir: by
    induction, before processing item i, every earlier item has
    probability k/(i-1) of being in the reservoir; item i is
    included with probability k/i by construction; and an earlier
    item already in the reservoir survives this step only if either
    item i is not selected (probability (i-k)/i) or item i is
    selected but doesn't overwrite that particular slot (probability
    k/i * (k-1)/k) - combining these, that earlier item's probability
    of still being included after this step works out to exactly
    k/i as well, matching item i's own inclusion probability.
    """
    if k < 0:
        raise ReservoirSamplingError("k must be non-negative")
    if rng is None:
        rng = random.Random()

    reservoir: list[T] = []
    for i, item in enumerate(stream, start=1):
        if i <= k:
            reservoir.append(item)
        else:
            j = rng.randint(1, i)
            if j <= k:
                reservoir[j - 1] = item

    return reservoir
