import unittest

from reservoir_sample_lib import ReservoirSampler


class TestReservoirSampler(unittest.TestCase):
    def test_rejects_non_positive_k(self):
        for bad in (0, -1, -100):
            with self.subTest(k=bad):
                with self.assertRaises(ValueError):
                    ReservoirSampler(bad)

    def test_rejects_non_integer_k(self):
        for bad in (1.5, "3", None, True):
            with self.subTest(k=bad):
                with self.assertRaises(ValueError):
                    ReservoirSampler(bad)  # type: ignore[arg-type]

    def test_accepts_positive_integer_k(self):
        s = ReservoirSampler(3)
        self.assertEqual(s.k, 3)

    def test_fewer_items_than_k_returns_all(self):
        s = ReservoirSampler(5, seed=1)
        result = s.sample([10, 20, 30])
        self.assertEqual(sorted(result), [10, 20, 30])
        self.assertEqual(s.seen, 3)
        self.assertEqual(len(s), 3)

    def test_exactly_k_items_returns_all(self):
        s = ReservoirSampler(3, seed=2)
        result = s.sample([1, 2, 3])
        self.assertEqual(sorted(result), [1, 2, 3])

    def test_more_items_than_k_returns_k(self):
        s = ReservoirSampler(3, seed=3)
        result = s.sample(range(100))
        self.assertEqual(len(result), 3)
        self.assertEqual(s.seen, 100)

    def test_sample_is_a_copy(self):
        s = ReservoirSampler(3, seed=4)
        result = s.sample([1, 2, 3])
        result.append(999)
        self.assertEqual(len(s), 3)
        self.assertNotIn(999, list(s))

    def test_reset_clears_state(self):
        s = ReservoirSampler(3, seed=5)
        s.sample(range(10))
        self.assertEqual(s.seen, 10)
        s.reset()
        self.assertEqual(s.seen, 0)
        self.assertEqual(len(s), 0)
        self.assertEqual(list(s), [])

    def test_sample_replaces_previous_stream(self):
        s = ReservoirSampler(2, seed=6)
        first = s.sample(range(100))
        second = s.sample(["a", "b", "c"])
        self.assertEqual(len(second), 2)
        self.assertTrue(all(isinstance(x, str) for x in second))
        self.assertEqual(s.seen, 3)

    def test_add_then_iterate(self):
        s = ReservoirSampler(3, seed=7)
        for i in range(10):
            s.add(i)
        self.assertEqual(len(list(s)), 3)

    def test_seed_is_deterministic(self):
        a = ReservoirSampler(4, seed=42).sample(range(50))
        b = ReservoirSampler(4, seed=42).sample(range(50))
        self.assertEqual(a, b)

    def test_different_seeds_generally_differ(self):
        a = ReservoirSampler(4, seed=1).sample(range(50))
        b = ReservoirSampler(4, seed=2).sample(range(50))
        self.assertNotEqual(a, b)

    def test_repr_contains_k_and_seen(self):
        s = ReservoirSampler(2, seed=8)
        s.sample([1, 2, 3])
        text = repr(s)
        self.assertIn("k=2", text)
        self.assertIn("seen=3", text)

    def test_zero_length_stream(self):
        s = ReservoirSampler(3, seed=9)
        self.assertEqual(s.sample([]), [])
        self.assertEqual(s.seen, 0)
        self.assertEqual(len(s), 0)

    def test_k_equals_one(self):
        s = ReservoirSampler(1, seed=10)
        result = s.sample(range(100))
        self.assertEqual(len(result), 1)
        self.assertIn(result[0], range(100))

    def test_large_k_smaller_than_stream(self):
        s = ReservoirSampler(1000, seed=11)
        result = s.sample(range(1000))
        self.assertEqual(sorted(result), list(range(1000)))


if __name__ == "__main__":
    unittest.main()
