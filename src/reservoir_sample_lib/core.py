"""Core implementation of reservoir sampling.

This module implements Algorithm R (Vitter, 1985) for maintaining a uniform
sample of size k from a stream whose length is not known in advance.  The
sampler consumes items one at a time and never needs to store more than k
items.

Why Algorithm R and not Algorithm L?  Algorithm R is the simplest correct
uniform sampler and has no tuning parameters.  Algorithm L is faster when k
is large, but it requires generating random numbers from a distribution and
has a more delicate acceptance rule.  For the small k values this library is
intended for, the extra complexity is not worth it.
"""

from __future__ import annotations

import random
from typing import Generic, Iterable, Iterator, List, Optional, TypeVar

T = TypeVar("T")


class ReservoirSampler(Generic[T]):
    """Uniformly sample up to *k* items from an iterable of unknown length.

    The sampler is stateful: feed it items with :meth:`add` or iterate over
    it with :meth:`sample`.  It stores at most *k* items at any time.

    Parameters
    ----------
    k:
        Maximum sample size.  Must be a positive integer.
    seed:
        Optional seed for the internal random number generator.  Supplying a
        seed makes the sampler deterministic, which is useful for tests and
        reproducible experiments.  In production leave it as ``None``.

    Raises
    ------
    ValueError
        If *k* is not a positive integer.
    """

    __slots__ = ("_k", "_rng", "_reservoir", "_count")

    def __init__(self, k: int, *, seed: Optional[int] = None) -> None:
        if not isinstance(k, int) or isinstance(k, bool) or k <= 0:
            raise ValueError("k must be a positive integer")
        self._k = k
        self._rng = random.Random(seed)
        self._reservoir: List[T] = []
        self._count = 0

    @property
    def k(self) -> int:
        """The maximum number of items the sampler will retain."""
        return self._k

    @property
    def seen(self) -> int:
        """Number of items added so far."""
        return self._count

    def add(self, item: T) -> None:
        """Offer one item to the sampler.

        The first *k* items are always retained.  After that, item number
        ``n`` (1-based) replaces a uniformly chosen member of the reservoir
        with probability ``k / n``.
        """
        self._count += 1
        if len(self._reservoir) < self._k:
            self._reservoir.append(item)
            return
        # Pick a random index in [0, count).  If it lands inside the
        # reservoir, replace that slot.  This is equivalent to accepting the
        # item with probability k / count and then choosing a victim
        # uniformly, but it uses a single random draw.
        idx = self._rng.randrange(self._count)
        if idx < self._k:
            self._reservoir[idx] = item

    def sample(self, items: Iterable[T]) -> List[T]:
        """Consume *items* and return the current reservoir as a list.

        The returned list is a copy; mutating it does not affect the
        sampler.  The sampler can be reused for another stream, in which
        case the previous reservoir is discarded first.
        """
        self.reset()
        for item in items:
            self.add(item)
        return list(self._reservoir)

    def reset(self) -> None:
        """Clear the reservoir and the item counter."""
        self._reservoir.clear()
        self._count = 0

    def __len__(self) -> int:
        """Number of items currently in the reservoir (at most ``k``)."""
        return len(self._reservoir)

    def __iter__(self) -> Iterator[T]:
        """Iterate over a snapshot of the current reservoir."""
        return iter(list(self._reservoir))

    def __repr__(self) -> str:
        return (
            f"ReservoirSampler(k={self._k!r}, seen={self._count!r}, "
            f"reservoir={self._reservoir!r})"
        )
