import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from timemachine import simulate_trade


class TestTimeMachine(unittest.TestCase):
    def test_counts_add_up(self):
        r = simulate_trade(100, 98, 104, simulations=2000, seed=1)
        self.assertEqual(r.hit_target + r.hit_stop + r.hit_neither, 2000)
        self.assertAlmostEqual(
            r.hit_target_pct + r.hit_stop_pct + r.hit_neither_pct, 100.0, places=6
        )

    def test_same_seed_same_result(self):
        a = simulate_trade(100, 98, 104, simulations=2000, seed=7)
        b = simulate_trade(100, 98, 104, simulations=2000, seed=7)
        self.assertEqual(a.hit_target, b.hit_target)
        self.assertEqual(a.hit_stop, b.hit_stop)

    def test_no_drift_is_coin_flip_and_blocked(self):
        # Symmetric trade, no trend: ~50/50, expected value ~0 -> BLOCK
        r = simulate_trade(100, 99, 101, simulations=10000, seed=42)
        self.assertAlmostEqual(r.hit_target_pct, 50.0, delta=3.0)
        self.assertEqual(r.verdict, "BLOCK")

    def test_strong_drift_passes(self):
        r = simulate_trade(100, 98, 104, drift_pct=0.6,
                           simulations=10000, seed=42)
        self.assertGreater(r.expected_r, 0.05)
        self.assertEqual(r.verdict, "OK")

    def test_short_trade(self):
        r = simulate_trade(100, 102, 96, drift_pct=0.6,
                           simulations=5000, seed=3)
        self.assertEqual(r.side, "SHORT")
        self.assertGreater(r.hit_target, 0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_trade(100, 100, 104)
        with self.assertRaises(ValueError):
            simulate_trade(100, 105, 104)  # long target, stop above entry
        with self.assertRaises(ValueError):
            simulate_trade(100, 98, 104, volatility_pct=0)


if __name__ == "__main__":
    unittest.main()
