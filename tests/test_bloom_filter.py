import pytest

from bloom_filter_impl import BloomFilter


class TestBloomFilter:
    def test_added_items_are_never_reported_absent(self):
        bf = BloomFilter(1000, 5)
        items = ["apple", "banana", "cherry", "date"]
        for item in items:
            bf.add(item)
        for item in items:
            assert bf.might_contain(item) is True

    def test_an_empty_filter_reports_nothing_as_present(self):
        bf = BloomFilter(1000, 5)
        assert bf.might_contain("anything") is False

    def test_a_definitely_unrelated_item_in_a_large_sparse_filter(self):
        bf = BloomFilter(10000, 5)
        bf.add("apple")
        assert bf.might_contain("completely_different_value") is False

    def test_false_positive_rate_stays_low_at_a_reasonable_load(self):
        bf = BloomFilter(1000, 5)
        for i in range(4):
            bf.add(f"item_{i}")
        false_positives = sum(
            1 for i in range(200) if bf.might_contain(f"unrelated_{i}")
        )
        assert false_positives < 20

    def test_a_non_positive_size_raises(self):
        with pytest.raises(ValueError):
            BloomFilter(0, 5)

    def test_a_non_positive_num_hashes_raises(self):
        with pytest.raises(ValueError):
            BloomFilter(100, 0)


class TestForCapacityConstructor:
    def test_items_added_up_to_the_expected_capacity_are_never_absent(self):
        bf = BloomFilter.for_capacity(expected_items=100, false_positive_rate=0.01)
        for i in range(100):
            bf.add(f"item_{i}")
        for i in range(100):
            assert bf.might_contain(f"item_{i}") is True

    def test_the_measured_false_positive_rate_roughly_matches_the_target(self):
        """The core correctness property: the optimal-size and
        optimal-hash-count formulas should actually produce a
        false-positive rate in the right ballpark when measured
        empirically against a large sample of items never added,
        not just added items never giving false negatives."""
        bf = BloomFilter.for_capacity(expected_items=100, false_positive_rate=0.01)
        for i in range(100):
            bf.add(f"item_{i}")
        sample_size = 1900
        false_positives = sum(
            1 for i in range(100, 100 + sample_size) if bf.might_contain(f"item_{i}")
        )
        measured_rate = false_positives / sample_size
        assert measured_rate < 0.05

    def test_an_invalid_false_positive_rate_raises(self):
        with pytest.raises(ValueError):
            BloomFilter.for_capacity(expected_items=100, false_positive_rate=1.5)
