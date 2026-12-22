# Strategy maths — Archipelago Altcoin Rotation

## Scoring: MPPM with gamma = 10

The race is scored by MPPM (Manipulation-Proof Performance Measure,
Goetzmann et al.) with risk aversion **gamma = 10**, annualised at
**365 periods/year**, over two split windows (UTC 2026-12-21 and
2026-12-22). For per-period excess returns `r_t` over the risk-free
rate `rf`:

```
MPPM = (1/(1-gamma)) * ln( mean_t[ ((1+r_t)/(1+rf))^ (1-gamma) ] ) * 365
```

With gamma = 10 the exponent is −9, so the measure is dominated by
the *worst* periods: a single −2% hour hurts far more than a +2%
hour helps. MPPM at this gamma behaves like a mean–variance score
with a very large variance penalty (approximately
`mean − (gamma/2)·variance` for small returns, i.e. `mean − 5σ²`).
Consequences for a 24h race:

1. **Variance control beats return chasing.** Halving σ quarters the
   penalty term.
2. **Drawdowns are asymmetric.** Avoiding one deep red hour is worth
   more than capturing one green hour.
3. The risk-free rate over 24h is negligible (a few bps annualised
   to ~0.01% daily), so `rf` barely moves the score; what matters is
   the distribution of hourly excess returns.

## Sizing: 60% deployed, 40% cash

Deploying fraction `w` of equity scales both mean and σ by `w`, so
the variance penalty scales by `w²`. At `w = 0.6` the penalty is
36% of a fully-invested book while keeping 60% of the upside —
near-optimal when the expected 24h drift is small relative to σ,
which is the honest prior for alts. The 40% cash buffer also means
the −1.2% equity stop corresponds to a −2% basket move, a level
that signals a genuine risk-off regime rather than noise.

## Diversification and the PAXG ballast

Basket: ETH $20k, SOL $15k, LINK $10k, PAXG $15k. The three alts
share a crypto beta factor, but LINK's oracle/infra driver and the
different beta loadings (SOL > ETH > LINK in typical 24h realised
vol) already cut idiosyncratic variance. PAXG (tokenised gold) is
the real diversifier: gold's 24h returns are roughly uncorrelated
with altcoins, and in risk-off hours gold often rises while alts
fall. Putting 25% of deployed capital (15% of equity) in PAXG
lowers portfolio σ materially for a small expected-return cost —
exactly the trade gamma = 10 rewards.

## Fee drag

Crypto fee is 0.1% per side. Entry on $60k costs **$60** (0.06% of
equity). Holding to the window end avoids the second $60 sell fee;
round-tripping or churning would need to earn back 0.12% of equity
before scoring anything, and each extra trade also adds return
variance. Hence: enter once in 12 tranches (satisfies the ≥10
window fills and ≥80% `mf1.<commit8>.<n>` tagging rules), then only
trade again if a risk rule fires.

## Risk rules

- **Stop-loss −1.2% equity ($98,800):** truncates the left tail that
  MPPM gamma=10 punishes most. Paying the $60 exit fee is cheap
  insurance against a −4% cascade hour.
- **Trailing take-profit:** after equity ≥ $100,900 (+0.9%), exit on
  a 0.35% retrace from peak — locks in a strong window instead of
  donating it back to variance.
- Between those bounds, doing nothing is the optimal action: no
  fees, no extra variance, full exposure to the basket's drift.
