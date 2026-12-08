#!/usr/bin/env python3
import io
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch

import hl_whale_radar
from hl_whale_radar import _decode_array_prefix, compute_mirror_sizes, format_table, main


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
        self.assertIn("+$50,000", tbl)
        self.assertIn("https://zerobox.fastmesh.dev/app/whale-copy-radar", tbl)
        self.assertNotIn("?ref=", tbl)

    def test_main_top_10_json_and_mirror_output(self) -> None:
        sample_whales = [
            {
                "display_name": f"Whale{i}",
                "trader": f"0x{i:040x}",
                "account_value_usd": 1_000_000.0,
                "day_pnl_usd": 10_000.0 * i,
                "week_pnl_usd": 100_000.0 * i,
                "all_time_pnl_usd": 500_000.0 * i,
                "open_positions": [],
            }
            for i in range(1, 11)
        ]
        sample_positions = [
            {
                "coin": "ETH",
                "side": "SHORT",
                "size": 100.0,
                "entry_px": 2500.0,
                "position_value_usd": 250_000.0,
                "unrealized_pnl_usd": 12_000.0,
                "leverage_x": 10.0,
            }
        ]
        buf = io.StringIO()
        with (
            patch.object(hl_whale_radar, "fetch_top_whales", return_value=sample_whales) as mock_top,
            patch.object(hl_whale_radar, "fetch_whale_positions", return_value=sample_positions),
            patch("sys.stdout", buf),
        ):
            rc = main(["--top", "10", "--positions", "2", "--my-equity", "2500", "--json"])
        self.assertEqual(rc, 0)
        mock_top.assert_called_once_with(limit=10)
        payload = json.loads(buf.getvalue())
        self.assertEqual(len(payload["whales"]), 10)
        self.assertEqual(payload["whales"][0]["mirror_positions"][0]["mirror_notional_usd"], 625.0)
        self.assertEqual(payload["web_dashboard"], "https://zerobox.fastmesh.dev/app/whale-copy-radar")
        self.assertNotIn("?ref=", buf.getvalue())

    def test_node_wrapper_help(self) -> None:
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        wrapper = Path(__file__).resolve().parent / "bin" / "hl-whales.mjs"
        proc = subprocess.run([node, str(wrapper), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("hl-whales", proc.stdout)
        self.assertIn("--top", proc.stdout)


if __name__ == "__main__":
    unittest.main()
