#!/usr/bin/env python3
"""Hyperliquid Whale Radar CLI — Live Mainnet Top-PnL Whales, Open Perp Positions & Mirror Position Sizer.

Free open-source retail trader CLI (zero external dependencies, Python 3.10+ stdlib).
Optional companion web dashboard & real-time alerts:
  https://zerobox.fastmesh.dev/app/whale-copy-radar
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

__version__ = "1.1.0"

HL_LEADERBOARD_URL = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
HL_INFO_URL = "https://api.hyperliquid.xyz/info"
WEB_DASHBOARD_URL = "https://zerobox.fastmesh.dev/app/whale-copy-radar"


def _safe_float(v: Any) -> Optional[float]:
    if v is None or isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _fmt_usd(amount: float, *, signed: bool = False) -> str:
    if amount < 0:
        return f"-${abs(amount):,.0f}"
    if signed and amount > 0:
        return f"+${amount:,.0f}"
    return f"${amount:,.0f}"


def _decode_array_prefix(raw_bytes: bytes, marker: str = '"leaderboardRows": [') -> List[Dict[str, Any]]:
    text = raw_bytes.decode("utf-8", errors="ignore")
    pos = text.find(marker)
    if pos < 0:
        pos = text.find("[")
        if pos < 0:
            return []
        idx = pos + 1
    else:
        idx = pos + len(marker)
    dec = json.JSONDecoder()
    rows: List[Dict[str, Any]] = []
    n = len(text)
    while idx < n:
        while idx < n and text[idx] in " \r\n\t,":
            idx += 1
        if idx >= n or text[idx] == "]":
            break
        try:
            obj, end = dec.raw_decode(text, idx)
        except json.JSONDecodeError:
            break
        if isinstance(obj, dict):
            rows.append(obj)
        idx = end
    return rows


def fetch_top_whales(limit: int = 10, min_account_usd: float = 50_000.0, timeout_s: int = 20) -> List[Dict[str, Any]]:
    """Fetch live Hyperliquid Mainnet leaderboard whales sorted by 7-day PnL."""
    req = urllib.request.Request(
        HL_LEADERBOARD_URL,
        headers={"User-Agent": f"hyperliquid-whale-radar-cli/{__version__}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        raw = resp.read(900_000)
    rows = _decode_array_prefix(raw)
    whales: List[Dict[str, Any]] = []
    for r in rows:
        acct = _safe_float(r.get("accountValue"))
        if acct is None or acct < min_account_usd:
            continue
        perfs = dict(r.get("windowPerformances") or {})
        day_p = perfs.get("day") or {}
        week_p = perfs.get("week") or {}
        all_p = perfs.get("allTime") or {}
        addr = str(r.get("ethAddress") or "")
        disp = str(r.get("displayName") or "").strip() or (f"{addr[:6]}...{addr[-4:]}" if len(addr) >= 12 else addr)
        whales.append({
            "display_name": disp,
            "trader": addr,
            "account_value_usd": round(acct, 2),
            "day_pnl_usd": round(float(_safe_float(day_p.get("pnl")) or 0.0), 2),
            "week_pnl_usd": round(float(_safe_float(week_p.get("pnl")) or 0.0), 2),
            "all_time_pnl_usd": round(float(_safe_float(all_p.get("pnl")) or 0.0), 2),
            "open_positions": [],
        })
    whales.sort(key=lambda w: w["week_pnl_usd"], reverse=True)
    return whales[: max(1, int(limit))]


def fetch_whale_positions(eth_address: str, timeout_s: int = 15) -> List[Dict[str, Any]]:
    """Fetch live open Hyperliquid perp positions via clearinghouseState."""
    payload = json.dumps({"type": "clearinghouseState", "user": eth_address}).encode("utf-8")
    req = urllib.request.Request(
        HL_INFO_URL,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": f"hyperliquid-whale-radar-cli/{__version__}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        data = json.loads(resp.read(2_000_000).decode("utf-8", errors="replace"))
    out: List[Dict[str, Any]] = []
    for entry in data.get("assetPositions") or []:
        pos = entry.get("position") if isinstance(entry, dict) else None
        if not isinstance(pos, dict):
            continue
        szi = _safe_float(pos.get("szi"))
        if szi is None or szi == 0.0:
            continue
        lev = pos.get("leverage") if isinstance(pos.get("leverage"), dict) else {}
        out.append({
            "coin": str(pos.get("coin") or ""),
            "side": "LONG" if szi > 0 else "SHORT",
            "size": round(abs(szi), 4),
            "entry_px": _safe_float(pos.get("entryPx")),
            "position_value_usd": _safe_float(pos.get("positionValue")),
            "unrealized_pnl_usd": _safe_float(pos.get("unrealizedPnl")),
            "leverage_x": _safe_float(lev.get("value")),
        })
    out.sort(key=lambda p: abs(float(p.get("position_value_usd") or 0.0)), reverse=True)
    return out


def compute_mirror_sizes(
    whale_account_usd: float,
    positions: List[Dict[str, Any]],
    my_equity_usd: float,
) -> List[Dict[str, Any]]:
    """Compute proportional mirror position notionals for a retail account size."""
    if whale_account_usd <= 0 or my_equity_usd <= 0:
        return []
    ratio = float(my_equity_usd) / float(whale_account_usd)
    sized: List[Dict[str, Any]] = []
    for p in positions:
        ntl = float(p.get("position_value_usd") or 0.0)
        sized.append({
            "coin": p.get("coin"),
            "side": p.get("side"),
            "leverage_x": p.get("leverage_x"),
            "whale_notional_usd": round(ntl, 2),
            "mirror_notional_usd": round(ntl * ratio, 2),
            "mirror_ratio_pct": round(ratio * 100.0, 6),
        })
    return sized


def format_table(whales: List[Dict[str, Any]], my_equity: float = 0.0) -> str:
    lines = [
        f"{'#':<3} {'Whale':<18} {'Account':>14} {'24h PnL':>13} {'7d PnL':>13}  Open Positions",
        "-" * 96,
    ]
    for idx, w in enumerate(whales, start=1):
        pos = w.get("open_positions") or []
        pos_str = ", ".join(
            f"{p['side']} {p['coin']} ({p.get('leverage_x') or '?'}x)" for p in pos[:3]
        ) or "-"
        lines.append(
            f"{idx:<3} {w['display_name'][:17]:<18} "
            f"{_fmt_usd(w['account_value_usd']):>14} "
            f"{_fmt_usd(w['day_pnl_usd'], signed=True):>13} "
            f"{_fmt_usd(w['week_pnl_usd'], signed=True):>13}  {pos_str}"
        )
        if my_equity > 0 and pos:
            sized = compute_mirror_sizes(w["account_value_usd"], pos[:3], my_equity)
            m_str = ", ".join(f"{s['side']} {s['coin']} ${s['mirror_notional_usd']:,.2f}" for s in sized)
            lines.append(f"    Mirror (${my_equity:,.0f} eq): {m_str}")
    lines.append("")
    lines.append(f"Optional companion web app (free live radar + optional alerts): {WEB_DASHBOARD_URL}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="hl-whales",
        description="Track live Hyperliquid Mainnet top-PnL whales, open perp positions & mirror position sizes.",
    )
    ap.add_argument("--top", type=int, default=10, help="Number of top 7d-PnL whales to show (default: 10)")
    ap.add_argument("--positions", type=int, default=3, help="Fetch live open perp positions for top N whales (default: 3)")
    ap.add_argument("--my-equity", type=float, default=0.0, help="Optional USDC account size for proportional mirror sizing")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = ap.parse_args(argv)

    try:
        whales = fetch_top_whales(limit=max(1, min(50, args.top)))
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"Error fetching Hyperliquid leaderboard: {exc}", file=sys.stderr)
        return 1

    for w in whales[: max(0, args.positions)]:
        try:
            w["open_positions"] = fetch_whale_positions(w["trader"])[:5]
        except Exception:
            w["open_positions"] = []
        if args.my_equity > 0 and w["open_positions"]:
            w["mirror_positions"] = compute_mirror_sizes(
                w["account_value_usd"], w["open_positions"], args.my_equity
            )

    if args.json:
        print(json.dumps({
            "version": __version__,
            "whales": whales,
            "web_dashboard": WEB_DASHBOARD_URL,
        }, indent=2))
    else:
        print(format_table(whales, my_equity=args.my_equity))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
