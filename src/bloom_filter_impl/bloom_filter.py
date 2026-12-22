"""A Bloom filter - a space-efficient probabilistic structure for
testing set membership, built from scratch - that can answer
"definitely not in the set" with certainty, but "possibly in the
set" only with some tunable probability of a false positive, and
never produces a false negative for anything actually added."""

from __future__ import annotations

import hashlib
import math

__all__ = ["BloomFilter"]


class BloomFilter:
    """A fixed-size bit array plus `num_hashes` independent hash
    functions (implemented by salting SHA-256 with a different
    integer per hash function, rather than needing `num_hashes`
    genuinely different hash algorithms).

    Adding an item sets the bit at each of its `num_hashes` hash
    positions to `1`. Checking membership looks up those same
    positions: if *any* of them is still `0`, the item was
    definitely never added (a `0` could only have been left behind
    if nothing had ever hashed to it); if *all* of them are `1`,
    the item is reported as present, but this can be a false
    positive, since those bits could have all been set by some
    combination of *other* items colliding on the same positions.
    """

    def __init__(self, size: int, num_hashes: int) -> None:
        if size <= 0:
            raise ValueError("size must be positive")
        if num_hashes <= 0:
            raise ValueError("num_hashes must be positive")

        self._size = size
        self._num_hashes = num_hashes
        self._bits = bytearray(size)

    @classmethod
    def for_capacity(cls, expected_items: int, false_positive_rate: float) -> "BloomFilter":
        """Builds a `BloomFilter` sized to hold roughly
        `expected_items` entries while keeping the false-positive
        rate near `false_positive_rate`, using the standard
        optimal-size and optimal-hash-count formulas for a Bloom
        filter.
        """
        if expected_items <= 0:
            raise ValueError("expected_items must be positive")
        if not 0 < false_positive_rate < 1:
            raise ValueError("false_positive_rate must be between 0 and 1")

        size = max(
            1,
            math.ceil(
                -(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)
            ),
        )
        num_hashes = max(1, round((size / expected_items) * math.log(2)))
        return cls(size, num_hashes)

    def _positions(self, item: str) -> list[int]:
        positions = []
        for seed in range(self._num_hashes):
            digest = hashlib.sha256(f"{seed}:{item}".encode("utf-8")).hexdigest()
            positions.append(int(digest, 16) % self._size)
        return positions

    def add(self, item: str) -> None:
        """Adds `item` to the filter."""
        for position in self._positions(item):
            self._bits[position] = 1

    def might_contain(self, item: str) -> bool:
        """Returns `False` only if `item` is *definitely* not in
        the filter. Returns `True` if `item` was definitely added,
        or - with probability roughly the filter's false-positive
        rate - if it was never added but happens to collide with
        the combined bit positions of other items."""
        return all(self._bits[position] == 1 for position in self._positions(item))
