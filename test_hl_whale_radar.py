#!/usr/bin/env python3
import unittest
from hl_whale_radar import _decode_array_prefix, compute_mirror_sizes, format_table


class TestWhaleRadarCli(unittest.TestCase):
    def test_decode_and_mirror_sizing(self) -> None:
        raw = b'{"leaderboardRows": [{"ethAddress":"0x1111111111111111111111111111111111111111","accountValue":"1000000"}]}'
        rows = _decode_array_prefix(raw)
        self.assertEqual(len(rows), 1)
        sized = compute_mirror_sizes(
            1_000_000.0,
            [{"coin": "BTC", "side": "LONG", "position_value_usd": 250_000.0, "leverage_x": 5.0}],
            2_500.0,
        )
        self.assertEqual(sized[0]["mirror_notional_usd"], 625.0)
        tbl = format_table(
            [{
                "display_name": "AlphaWhale",
                "account_value_usd": 1_000_000.0,
                "day_pnl_usd": 50_000.0,
                "week_pnl_usd": 310_000.0,
                "open_positions": [{"coin": "BTC", "side": "LONG", "position_value_usd": 250_000.0, "leverage_x": 5.0}],
            }],
            my_equity=2_500.0,
        )
        self.assertIn("AlphaWhale", tbl)
        self.assertIn("zerobox.fastmesh.dev/app/whale-copy-radar", tbl)


if __name__ == "__main__":
    unittest.main()
