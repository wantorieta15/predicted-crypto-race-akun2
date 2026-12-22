# Archipelago Altcoin Rotation — predicted.gg Crypto Race Bot

[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/wantorieta15/predicted-crypto-race-akun2/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/wantorieta15/predicted-crypto-race-akun2/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)
![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)
![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-orange.svg)

A live paper-trading bot for the make.fun **predicted-crypto-race-02**
bounty on [predicted.gg](https://predicted.gg): race a fresh agent for
24 hours on a $100,000 paper account, crypto cash-only (no shorting),
0.1% fee per side.

## Strategy

Long-only diversified basket sized at **60% of equity** ($60k of
$100k), entered as **12 tagged market-order tranches** (3 per symbol,
interleaved), then held to the end of the window:

| Symbol   | Notional | Role                                        |
|----------|---------:|---------------------------------------------|
| ETH-USD  |  $20,000 | Large-cap alt beta                          |
| SOL-USD  |  $15,000 | High-beta alt                               |
| LINK-USD |  $10,000 | Oracle/infra alt, different driver          |
| PAXG-USD |  $15,000 | Tokenised gold — volatility ballast         |

PAXG is the key diversifier: gold's returns are weakly correlated
with altcoins over a 24h window, so a quarter of the deployed capital
sits in an asset that does not fall with the alts in a risk-off hour.
That dampens portfolio variance — which the MPPM score (gamma = 10)
punishes heavily — without giving up the alt upside.

Risk rules, polled from the account endpoint:

- **Stop-loss:** equity ≤ $98,800 (−1.2%) → sell everything.
- **Trailing take-profit:** once equity ≥ $100,900, exit if equity
  retraces 0.35% below its running peak.
- Otherwise **hold**: selling early would pay another 0.1% fee on
  $60k ($60) for no scoring benefit.

Every order is tagged `mf1.<commit8>.<n>` (100% of entry orders,
above the 80% requirement), and the 12 tranche fills clear the
minimum of 10 window fills.

See [strategy.md](strategy.md) for the MPPM/fee/sizing maths.

## Running

```bash
export CT_API_KEY=<your predicted.gg key>
export RACE_COMMIT8=$(git rev-parse --short=8 HEAD)
python3 bot.py
```

`main.py` is the sandbox entry point: it copies the bound
`PREDICTED.json` receipt into the output directory for scoring.

## Risks

Paper trading only — no real funds. Crypto can fall sharply inside
24 hours; the stop-loss caps the basket's drawdown but gap moves and
fees (0.1% per side, ~$60 entry on $60k) still apply. Past rotation
behaviour does not guarantee the race window.
