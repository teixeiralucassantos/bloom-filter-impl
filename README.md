# bloom-filter-impl

A Bloom filter - a space-efficient probabilistic structure for
testing set membership - built entirely from scratch.

## Decisions worth knowing

- **A Bloom filter can answer "definitely not in the set" with
  certainty, but "possibly in the set" only with some tunable
  probability of a false positive** - it never produces a false
  negative for anything actually added, since adding an item only
  ever sets bits to `1`, never clears one back to `0`.
- **The `num_hashes` independent hash functions are implemented
  by salting SHA-256 with a different integer per hash function**,
  rather than requiring `num_hashes` genuinely different hash
  algorithms - this is a common, practical approach since a single
  strong hash function salted differently behaves independently
  enough for the filter's probabilistic guarantees to hold.
- **`might_contain` returns `False` the moment any one of an
  item's hash positions is still `0`** - a `0` bit could only have
  been left behind if nothing had ever hashed to it, so this is a
  certain answer. Returning `True` means every position happened
  to be `1`, which could be a genuine hit or a coincidental
  collision from other items.
- **`for_capacity` sizes the filter using the standard optimal-
  size and optimal-hash-count formulas** (`size = -(n * ln(p)) /
  (ln(2))^2`, `num_hashes = (size / n) * ln(2)`), so a caller who
  knows roughly how many items they expect to add and their
  tolerance for false positives doesn't need to work out the bit-
  array size or hash count by hand.

## Usage

```python
from bloom_filter_impl import BloomFilter

bf = BloomFilter.for_capacity(expected_items=10000, false_positive_rate=0.01)
bf.add("https://example.com/page/1")
bf.might_contain("https://example.com/page/1")  # True
bf.might_contain("https://example.com/page/999")  # almost certainly False
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: a web-crawler
visited-URL scenario, an empty-filter case, invalid-argument error
cases, and a measurement of the actual false-positive rate against
a large sample of items never added, confirming it stays in the
right ballpark of the configured target rate.

- `test_the_measured_false_positive_rate_roughly_matches_the_target`
  is the strongest available correctness check for the
  probabilistic guarantee itself - confirming the optimal-size
  formulas actually produce a false-positive rate close to what
  was requested, not merely that added items are never falsely
  reported absent.

## Known limitations

- Supports only `add` and `might_contain`; a standard Bloom
  filter cannot support deletion (clearing a bit could silently
  remove some *other* item that also hashed to that same bit).
- Size and hash count are fixed once constructed; growing the
  expected capacity later would require rebuilding a new, larger
  filter and re-adding every item.
