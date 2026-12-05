# reservoir-sample-lib

Uniformly sample up to `k` items from an iterable of unknown length in a single pass, using O(k) memory.

## Usage

```python
from reservoir_sample_lib import ReservoirSampler

# Sample 3 items from a stream of 1000.
sampler = ReservoirSampler(3, seed=42)
sample = sampler.sample(range(1000))
print(sample)          # e.g. [123, 456, 789]
print(sampler.seen)    # 1000
```

You can also feed items one at a time:

```python
sampler = ReservoirSampler(2)
for line in ["a", "b", "c", "d"]:
    sampler.add(line)
print(list(sampler))
```

## Why this exists

Streaming data often has an unknown length: log lines, sensor readings, database
rows.  If you need a representative sample and cannot store the whole stream,
the reservoir sampler gives you a uniform sample of size `k` after one pass.
The trade-off is that the sample is not a prefix and not a fixed set; it changes
as new items arrive, and two runs with different random seeds will generally
produce different samples.  If you need a reproducible sample, pass a `seed`.

## API

- `ReservoirSampler(k, *, seed=None)` — create a sampler.  `k` must be a
  positive integer; `seed` is optional and makes the random choices
  deterministic.
- `.add(item)` — offer one item to the sampler.
- `.sample(iterable)` — reset the sampler, consume the iterable, and return a
  list of up to `k` items.
- `.reset()` — clear the reservoir and the item counter.
- `.k` — the maximum sample size.
- `.seen` — the number of items added so far.
- `len(sampler)` — the current reservoir size (at most `k`).
- `iter(sampler)` — iterate over a snapshot of the current reservoir.

## Edge cases

- If the stream has fewer than `k` items, the sample contains all of them.
- `sample()` resets the sampler first, so calling it twice does not mix the two
  streams.  Use `add()` directly if you want to accumulate across calls.
- The reservoir is a list, so iteration order is the order in which items were
  retained, not the order of the stream.

## Design notes

The window stores values eagerly rather than keeping running aggregates. Running
sums drift with floating point over long streams, and recomputing from a small
buffer is cheap enough that the drift is not worth the speed.

