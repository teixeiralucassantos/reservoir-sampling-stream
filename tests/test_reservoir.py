import random
from collections import Counter

import pytest

from reservoir_sampling_stream import ReservoirSamplingError, sample_stream


class TestBasicBehavior:
    def test_sample_size_matches_k_when_stream_is_larger(self):
        sample = sample_stream(range(100), 10, rng=random.Random(1))
        assert len(sample) == 10

    def test_sample_contains_no_duplicates(self):
        sample = sample_stream(range(100), 10, rng=random.Random(1))
        assert len(set(sample)) == len(sample)

    def test_every_sampled_item_actually_came_from_the_stream(self):
        stream = list(range(100))
        sample = sample_stream(stream, 10, rng=random.Random(1))
        assert all(item in stream for item in sample)

    def test_k_larger_than_the_stream_returns_the_whole_stream(self):
        assert sorted(sample_stream([1, 2, 3], 10)) == [1, 2, 3]

    def test_k_equal_to_the_stream_length_returns_everything(self):
        assert sorted(sample_stream([1, 2, 3], 3)) == [1, 2, 3]

    def test_k_zero_returns_an_empty_sample(self):
        assert sample_stream([1, 2, 3], 0) == []

    def test_an_empty_stream_returns_an_empty_sample(self):
        assert sample_stream([], 5) == []


class TestValidation:
    def test_a_negative_k_is_rejected(self):
        with pytest.raises(ReservoirSamplingError):
            sample_stream([1, 2, 3], -1)


class TestUniformity:
    def test_every_item_is_sampled_with_roughly_equal_probability(self):
        """The core correctness property of reservoir sampling: over
        many independent trials, every item in the stream should be
        included in the final sample with probability close to k/n,
        regardless of its position in the stream - checked directly
        by counting inclusion frequency across 20,000 trials and
        confirming no item deviates far from the theoretical k/n."""
        n, k, trials = 20, 5, 20000
        counts = Counter()
        rng = random.Random(42)
        for _ in range(trials):
            counts.update(sample_stream(range(n), k, rng=rng))

        expected_probability = k / n
        for item in range(n):
            observed_probability = counts[item] / trials
            assert abs(observed_probability - expected_probability) < 0.02

    def test_early_stream_items_are_not_systematically_favored_or_disfavored(self):
        """A naive (and common) bug in reservoir sampling
        implementations is accidentally favoring items seen early
        (by never properly giving later items a fair chance to
        displace them) - checked by comparing the inclusion rate of
        the very first item against the very last item in the
        stream across many trials."""
        n, k, trials = 50, 5, 20000
        first_item_count = 0
        last_item_count = 0
        rng = random.Random(7)
        for _ in range(trials):
            sample = sample_stream(range(n), k, rng=rng)
            if 0 in sample:
                first_item_count += 1
            if n - 1 in sample:
                last_item_count += 1

        first_rate = first_item_count / trials
        last_rate = last_item_count / trials
        assert abs(first_rate - last_rate) < 0.02
