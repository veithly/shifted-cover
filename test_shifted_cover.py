from itertools import product
import random
import unittest

from shifted_cover import Cover, aligned, greedy, verify


def members(mask):
    return {t for t in range(mask.bit_length()) if mask & (1 << t)}


def reference(targets, masks):
    need = members(targets)
    sets = list(map(members, masks))
    chosen = []
    while need and sets:
        best = max(range(len(sets)), key=lambda i: len(need & sets[i]))
        if not need & sets[best]:
            break
        need -= sets[best]
        chosen.append(best)
    for i in reversed(tuple(chosen)):
        other = set().union(*(sets[j] for j in chosen if i != j))
        if not (sets[i] & members(targets)) - other:
            chosen.remove(i)
    return tuple(chosen), need


class TestCover(unittest.TestCase):
    def check(self, targets, masks):
        got = greedy(targets, iter(masks))
        self.assertTrue(verify(targets, iter(masks), got))
        self.assertEqual((got.indices, members(got.missing)), reference(targets, masks))

    def test_all_tiny_boards(self):
        for t, a, b, c in product(range(8), repeat=4):
            self.check(t, [a,b,c])

    def test_larger_boards(self):
        rng = random.Random(783)
        for _ in range(250):
            masks = [rng.getrandbits(111) for _ in range(rng.randrange(20))]
            self.check(rng.getrandbits(123), masks)

    def test_alignment(self):
        for events in range(32):
            for offsets in product(range(-4,5), repeat=2):
                expected = {t for t in members(29)
                            if all(t+d in members(events) for d in offsets)}
                self.assertEqual(members(aligned(events, offsets, 29)), expected)

    def test_reverse_deletion(self):
        self.assertEqual(greedy(63, [15,19,44]).indices, (1,2))

    def test_limits(self):
        self.assertEqual(aligned(0, [], 23), 23)
        for d in (10**50, -(10**50)):
            self.assertEqual(aligned(7, [d], 7), 0)
        self.assertEqual(greedy(12, []), Cover((), (), 12))
        self.assertTrue(verify(0, [], Cover((), (), 0)))

    def test_reject_corruption(self):
        for forged in (Cover((0,), (0,), 4), Cover((0,1), (1,2), 0),
                       Cover((0,0,1), (0,0,2), 0), Cover((1,9), (2,0), 0),
                       Cover((0,1),(0,10**50),0), Cover((0,1), (0,2), 1)):
            self.assertFalse(verify(7, [3,6], forged))

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            aligned(3, [False], 7)
        with self.assertRaises(TypeError):
            greedy(1, [True])
        with self.assertRaises(ValueError):
            greedy(0, [-1])
        with self.assertRaises(ValueError):
            verify(-1, [], Cover((), (), 0))
