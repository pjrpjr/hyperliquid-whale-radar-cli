# Hyperliquid Whale Radar CLI

Zero-dependency command-line utility that fetches **live Hyperliquid Mainnet top-PnL whales**, inspects real-time open perpetual positions (`clearinghouseState`), and calculates proportional **mirror position sizes** for your personal trading equity.

## 1-Line Zero-Install Run

Run immediately with **`uvx`** (Python) or **`npx`** (Node.js + Python 3.10+):

```bash
# Run via uvx (zero install)
uvx --from git+https://github.com/pjrpjr/hyperliquid-whale-radar-cli hl-whales

# Run via npx (zero registry, zero npm dependencies)
npx github:pjrpjr/hyperliquid-whale-radar-cli --top 10
```

## Common Examples

```bash
# Top 5 whales by 7-day PnL + live open perp positions + mirror sizing for a $2,500 account
uvx --from git+https://github.com/pjrpjr/hyperliquid-whale-radar-cli hl-whales --top 5 --positions 3 --my-equity 2500

# Same via npx
npx github:pjrpjr/hyperliquid-whale-radar-cli --top 5 --positions 3 --my-equity 2500

# Emit JSON for personal scripts or spreadsheets
npx github:pjrpjr/hyperliquid-whale-radar-cli --top 10 --positions 3 --json
```

### Local Install (Optional)

```bash
pip install git+https://github.com/pjrpjr/hyperliquid-whale-radar-cli
hl-whales --top 10 --positions 3 --my-equity 2500
```

## Sample Output

```text
#   Whale                     Account       24h PnL        7d PnL  Open Positions
------------------------------------------------------------------------------------------------
1   0x87f9...e2cf        $113,626,540     +$838,018  +$32,459,330  -
2   BobbyBigSize          $28,210,501     +$260,185  +$23,907,146  SHORT BTC (30.0x), SHORT ETH (25.0x), SHORT SOL (20.0x)
    Mirror ($2,500 eq): SHORT BTC $4,392.69, SHORT ETH $1,708.60, SHORT SOL $718.43
3   0xdf95...7d72         $49,000,725     +$350,324  +$17,121,633  SHORT BTC (40.0x), SHORT ETH (25.0x), SHORT HYPE (10.0x)
    Mirror ($2,500 eq): SHORT BTC $2,027.21, SHORT ETH $1,926.64, SHORT HYPE $299.44
4   0xfc27...9d9d         $37,320,906     +$642,595  +$15,246,858  -
5   0xecb6...2b00         $80,145,743     +$701,094  +$12,661,717  -
```

## Free CLI vs. Optional Companion Web App

| Capability | This CLI (MIT · Free) | Companion Web App |
| --- | --- | --- |
| Live Hyperliquid leaderboard & open perp positions | Unlimited, free | Free browser table |
| Proportional mirror position sizer & JSON export | Unlimited, free | Interactive browser calculator |
| 24/7 entry / flip / close alerts (Telegram & browser) | Manual terminal runs only | Optional paid alerts |

- **Optional Companion Web App:** [https://zerobox.fastmesh.dev/app/whale-copy-radar](https://zerobox.fastmesh.dev/app/whale-copy-radar)

## License

MIT — see [LICENSE](LICENSE). Personal open-source trading utility; not financial advice.
