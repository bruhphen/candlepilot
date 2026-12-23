import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from risk import make_ticket, position_size


class TestPositionSize(unittest.TestCase):
    def test_basic_sizing(self):
        # 1% of 100000 = 1000 risk, 5 per share -> 200 shares
        self.assertEqual(position_size(100000, 1.0, 250, 245), 200)

    def test_rounds_down_never_up(self):
        # 1000 / 3 = 333.33 -> 333, so risk never exceeds budget
        self.assertEqual(position_size(100000, 1.0, 100, 97), 333)

    def test_short_side_distance(self):
        self.assertEqual(position_size(50000, 2.0, 100, 105), 200)

    def test_zero_qty_when_budget_too_small(self):
        self.assertEqual(position_size(1000, 1.0, 500, 400), 0)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            position_size(0, 1.0, 100, 95)
        with self.assertRaises(ValueError):
            position_size(100000, 0, 100, 95)
        with self.assertRaises(ValueError):
            position_size(100000, 1.0, 100, 100)


class TestTicket(unittest.TestCase):
    def test_long_ticket(self):
        t = make_ticket("demo", 100000, 1.0, 250, 245, 262.5)
        self.assertEqual(t.side, "LONG")
        self.assertEqual(t.qty, 200)
        self.assertEqual(t.risk_amount, 1000.0)
        self.assertEqual(t.reward_amount, 2500.0)
        self.assertEqual(t.reward_risk_ratio, 2.5)

    def test_short_ticket(self):
        t = make_ticket("demo", 100000, 1.0, 250, 255, 240)
        self.assertEqual(t.side, "SHORT")
        self.assertEqual(t.qty, 200)
        self.assertEqual(t.reward_risk_ratio, 2.0)

    def test_stop_on_wrong_side_rejected(self):
        with self.assertRaises(ValueError):
            make_ticket("demo", 100000, 1.0, 250, 255, 262.5)  # long, stop above
        with self.assertRaises(ValueError):
            make_ticket("demo", 100000, 1.0, 250, 245, 240)    # short, stop below


if __name__ == "__main__":
    unittest.main()
