# Hyperliquid Whale Radar CLI

Zero-dependency Python 3.10+ terminal utility that streams **live Hyperliquid Mainnet top-PnL whales**, inspects real-time open perpetual positions (`clearinghouseState`), and computes proportional **Mirror Position Sizes** for your personal trading equity.

> **Live Web Radar, Interactive Position Sizer & Real-Time $19/mo Whale Alerts:**
> - Web App (Free top-5 live table + instant Creem / Base USDC Pro Alerts): [https://zerobox.fastmesh.dev/app/whale-copy-radar](https://zerobox.fastmesh.dev/app/whale-copy-radar?ref=gh_whale_cli)
> - Telegram Mini App: [https://zerobox.fastmesh.dev/app/tg-miniapp](https://zerobox.fastmesh.dev/app/tg-miniapp?ref=gh_whale_cli)

## Quick Start (Zero Dependencies)

```bash
git clone https://github.com/pjrpjr/hyperliquid-whale-radar-cli.git
cd hyperliquid-whale-radar-cli

# Show top 10 Hyperliquid whales by 7d PnL + live open perp positions for the top 3
python3 hl_whale_radar.py --top 10 --positions 3

# Compute proportional mirror position sizes for a $2,500 trading account
python3 hl_whale_radar.py --top 5 --positions 3 --my-equity 2500

# Export JSON for personal scripts
python3 hl_whale_radar.py --top 10 --positions 5 --json
```

## Installable Console Script

```bash
pip install .
hl-whales --top 10 --positions 3 --my-equity 2500
```

## Want 24/7 Real-Time Entry/Flip/Close Alerts?

Running a CLI manually misses fast perp entries and flips. Activate automated Telegram/Discord/Webhook alerts and unlock all 25 whale wallets + CSV export on the live web app:

- **Live Whale Radar & Alerts:** [https://zerobox.fastmesh.dev/app/whale-copy-radar](https://zerobox.fastmesh.dev/app/whale-copy-radar?ref=gh_whale_cli)
- **Live Polymarket Odds & Base USDC Pool Calculator:** [https://zerobox.fastmesh.dev/app/pulse-arena-pool](https://zerobox.fastmesh.dev/app/pulse-arena-pool?ref=gh_whale_cli)
- **Base Aave V3 Yield & Exchange Fee Comparator:** [https://zerobox.fastmesh.dev/app/yield-card-arb](https://zerobox.fastmesh.dev/app/yield-card-arb?ref=gh_whale_cli)

## License

MIT — pure open-source retail trading utility. Not financial advice.
