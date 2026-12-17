"""Integer bitsets for pattern alignment and small, checkable set covers."""

from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from typing import Iterable


def _mask(x: int) -> int:
    if type(x) is not int:
        raise TypeError("expected an integer bitset")
    if x < 0:
        raise ValueError("bitsets must be nonnegative")
    return x


def aligned(events: int, offsets: Iterable[int], targets: int) -> int:
    """Subset of target times t with an event at t+d for every offset d."""
    events, result = _mask(events), _mask(targets)
    for d in offsets:
        if type(d) is not int:
            raise TypeError("offsets must be integers")
        if d >= 0:
            result &= 0 if d >= events.bit_length() else events >> d
        else:
            result &= 0 if -d >= result.bit_length() else events << (-d)
    return result


@dataclass(frozen=True)
class Cover:
    indices: tuple[int, ...]
    witnesses: tuple[int, ...]
    missing: int


def greedy(targets: int, candidates: Iterable[int]) -> Cover:
    """Greedy with lazy gains and a reverse deletion pass. Not minimum size."""
    need = _mask(targets)
    masks = [_mask(c) & need for c in candidates]
    heap = [(-c.bit_count(), i) for i, c in enumerate(masks) if c]
    heapify(heap)
    chosen, prefix = [], [0]
    while need and heap:
        neg, i = heappop(heap)
        gain = (masks[i] & need).bit_count()
        if not gain:
            continue
        # Gains never increase: a current heap leader is also a true leader.
        if -neg != gain:
            heappush(heap, (-gain, i))
            continue
        chosen.append(i)
        prefix.append(prefix[-1] | masks[i])
        need &= ~masks[i]

    keep, witnesses, suffix = [], [], 0
    for j in range(len(chosen)-1, -1, -1):
        i = chosen[j]
        private = masks[i] & ~(prefix[j] | suffix)
        if private:
            keep.append(i)
            witnesses.append((private & -private).bit_length()-1)
            suffix |= masks[i]
    return Cover(tuple(reversed(keep)), tuple(reversed(witnesses)), need)


def verify(targets: int, candidates: Iterable[int], answer: Cover) -> bool:
    """Check coverage, exact missing mask, and a private bit per selected set."""
    targets = _mask(targets)
    masks = [_mask(c) & targets for c in candidates]
    if not isinstance(answer, Cover):
        return False
    ids, bits = answer.indices, answer.witnesses
    if type(ids) is not tuple or type(bits) is not tuple or len(ids) != len(bits):
        return False
    if type(answer.missing) is not int:
        return False
    residual = targets
    for m in masks:
        residual &= ~m
    if answer.missing != residual:
        return False
    visited = repeated = 0
    for i, b in zip(ids, bits):
        if type(i) is not int or not 0 <= i < len(masks):
            return False
        if type(b) is not int or not 0 <= b < targets.bit_length():
            return False
        if not (masks[i] >> b) & 1:
            return False
        repeated |= visited & masks[i]
        visited |= masks[i]
    return visited == targets ^ residual and all(not (repeated >> b) & 1 for b in bits)
