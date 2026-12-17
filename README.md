# Shifted Cover

Find times that match several event patterns, then choose a small set of patterns
that covers every reachable target time. A separate checker verifies which targets
are unreachable and why no chosen pattern can be dropped. Python 3.10+, no dependencies.

### Example: monitoring a five-slot service window

Events were recorded at times 0, 2 and 4. A target is explained by an event at
the same time, by one in the following slot, or by two events straddling the slot.

```pycon
>>> from shifted_cover import aligned, greedy, verify
>>> events, targets = 0b10101, 0b11111
>>> masks = [aligned(events, pattern, targets) for pattern in [(0,), (1,), (-1, 1)]]
>>> masks
[21, 10, 10]
>>> answer = greedy(targets, masks)
>>> answer
Cover(indices=(0, 1), witnesses=(0, 1), missing=0)
>>> verify(targets, masks, answer)
True
>>> greedy(0b111111, masks).missing
32

```

Bit zero is time zero. For each requested offset d, an event must be present
at time t+d; negative times have no event. The empty pattern matches every target.
Masks are nonnegative Python integers. Offset signs are unrestricted.

The lazy heap chooses the largest number of still-uncovered targets, breaking
ties by the earliest candidate. Stale gains are upper bounds and are recomputed
when they reach the top. Reverse deletion then removes redundant choices. The
certificate gives one private target position per retained set. The checker
accepts any valid irredundant cover, **not** just this greedy output. Irredundant
does not mean minimum cardinality: a different combination may be smaller.

For m candidates, k greedy choices and B machine words per bitset, storage is
O((m+k)B + m). Up to O(m(k+1)) heap pops each cost O(B + log(m+1)). Dense
bounded time ranges are the intended use: sparse times with enormous indices
are better represented with sets.

Run `python -m unittest -q` and `python -m doctest README.md shifted_cover.py`.
MIT licensed.
