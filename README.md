# reservoir-sampling-stream

Reservoir sampling (Algorithm R), built entirely from scratch:
picks a uniform random sample of a fixed size k from a stream of
unknown or unbounded length, in a single pass, using only O(k)
memory regardless of how long the stream turns out to be.

## Decisions worth knowing

- **The replacement probability for the i-th item is exactly k/i**,
  and if it's selected for replacement, the slot it displaces is
  chosen uniformly among the k reservoir slots. This specific
  combination is what makes every item seen so far equally likely
  to survive into the final reservoir - a short inductive argument
  (detailed in the source) confirms that after processing i items,
  every one of them independently has exactly a k/i probability of
  still being in the reservoir, matching every other item's
  probability regardless of how early or late it was seen.
- **The stream is never materialized into a list or counted in
  advance** - it's consumed via a single `for` loop over whatever
  iterable is passed in, which is what lets this work correctly on
  a generator of effectively unbounded or unknown length, not just
  on a list whose size could be checked upfront.
- **Early items are not favored just because they fill the
  reservoir first.** This is checked directly in both the tests and
  the demo by comparing the long-run inclusion rate of the very
  first stream item against the very last one - a common subtle bug
  in from-scratch implementations is getting the replacement
  probability's denominator wrong in a way that silently biases
  toward (or against) early arrivals.

## Usage

```python
from reservoir_sampling_stream import sample_stream

sample_stream(range(10000), 5)  # 5 uniformly random items from the stream
```

## Tests

`pytest` (10 tests) plus an end-to-end demo: a simulated unknown-
length log-stream scenario, degenerate cases (k larger than the
stream, k=0, an empty stream), rejecting a negative k, and a
30,000-trial statistical check of the uniform-inclusion-probability
property across every position in the stream.

- `test_every_item_is_sampled_with_roughly_equal_probability` and
  `test_early_stream_items_are_not_systematically_favored_or_disfavored`
  (plus the demo's larger-scale version of both) are the strongest
  available correctness checks - a reservoir sampling
  implementation can look superficially correct (always return k
  distinct items) while still being statistically biased, which
  only shows up by actually measuring inclusion frequency across
  many trials.

## Known limitations

- This samples without replacement and gives every item equal
  weight; a weighted-reservoir variant (where some items should be
  more likely to be sampled than others) is a related but different
  algorithm, not provided here.
- The statistical uniformity checks are probabilistic, not exact -
  they use a generous tolerance (2 percentage points) to avoid
  flaky failures from ordinary sampling variance, so an extremely
  subtle bias could in principle slip past them undetected.
