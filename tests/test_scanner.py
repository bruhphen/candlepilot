import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scanner import Candle, detect_setups, ema, scan

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data" / "watchlist.csv"


def make_candles(closes, volumes=None):
    volumes = volumes or [100_000] * len(closes)
    candles = []
    for i, (close, volume) in enumerate(zip(closes, volumes)):
        candles.append(Candle(
            date=f"2026-01-{i + 1:02d}" if i < 31 else f"2026-02-{i - 30:02d}",
            open=close, high=close * 1.004, low=close * 0.996,
            close=close, volume=volume,
        ))
    return candles


class TestScanner(unittest.TestCase):
    def test_ema_of_flat_series_is_flat(self):
        self.assertEqual(ema([10.0] * 30, 9), [10.0] * 30)

    def test_breakout_and_volume_spike(self):
        closes = [100.0] * 59 + [106.5]
        volumes = [100_000] * 59 + [310_000]
        setups = detect_setups(make_candles(closes, volumes))
        self.assertIn("BREAKOUT", setups)
        self.assertIn("VOLUME_SPIKE", setups)

    def test_quiet_chart_no_setup(self):
        setups = detect_setups(make_candles([100.0] * 60))
        self.assertEqual(setups, [])

    def test_too_few_bars_no_setup(self):
        self.assertEqual(detect_setups(make_candles([100.0] * 10)), [])

    def test_sample_data_scans(self):
        hits, checked = scan(SAMPLE)
        self.assertEqual(checked, 12)
        symbols = {h.symbol for h in hits}
        self.assertIn("ALPHA", symbols)
        alpha = next(h for h in hits if h.symbol == "ALPHA")
        self.assertIn("BREAKOUT", alpha.setups)
        self.assertIn("VOLUME_SPIKE", alpha.setups)


if __name__ == "__main__":
    unittest.main()
