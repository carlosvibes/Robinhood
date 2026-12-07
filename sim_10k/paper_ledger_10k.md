# $10,000 Forward Paper Track

> **SIM-ONLY. PAPER. NO LIVE ORDERS.** Parallel paper account, notional **$10,000**, run by the SAME
> decision engine used live each session — but with the `$10k` rails (`RULESET_10K.md`): full
> liquid-leader universe, scaled sizing, and the sim-only Phase-2 shorts / spreads Carlos approved for
> modeling on 2026-12-07. **Nothing here places a real order or changes the live ~$500 account.**

## Why this exists
The 3-month backtest (`RESULTS_10K.md`) is a *mechanical* model. This forward track is the *faithful*
test: each trading day the live engine already reads regime + hunts setups; here we additionally record
**what the $10k engine would have done** with the same read — entries, stops, targets, management, and
paper P&L — so that over weeks we accumulate a real, discretionary-quality sample at $10k. This is the
evidence base for any future capital / Phase-2 decision.

## Method
- Logged **once per day at the EOD close** (folded into the EOD routine).
- Starting paper equity: **$10,000.00** (as of 2026-12-07).
- Same entry-quality bar, RR≥1.5, scale-half+trail, flat-by-close, reserve 25% as the $10k spec.
  (No PDT cap — federal rule eliminated 2026-06-04; removed from live rails 2026-12-07.)
- Legal-vs-sim tagged on every entry: `LONG`/`PUT` = live-legal expression; `SHORT`/`SPREAD` = SIM-ONLY.
- Paper P&L is marked honestly (equity moves are exact for stock legs; option legs flagged as estimates).

## Running paper equity
| As of | Paper equity | Δ day | Cumulative |
|---|---|---|---|
| 2026-12-07 (open) | $10,000.00 | — | — |
| 2026-12-07 (close) | $10,000.00 | $0.00 (no trade) | +0.00% |

---

## Daily paper log

### 2026-12-07 (Mon) — track opened
Regime (live read, carried over): risk-off tech-led continuation, day 2; SPY/QQQ/IWM all < VWAP most of
the session, persistent grind lower (QQQ ~−1.7%), no clean bounce-to-VWAP-failure to fade.
**FINALIZED at EOD — 2026-12-07 paper result: NO TRADE. Paper equity unchanged $10,000.00.**
Verified against today's 30-min leader data run through the harness logic:
- **Regime:** SPY & QQQ both < session VWAP essentially all day (risk-off). → **no coincident long confirm**, so every long is gated out — including META (+1.8% off its open, strong intraday) and NVDA/AVGO (recovered green intraday): the regime gate correctly blocks countertrend longs into a risk-off index tape.
- **Short / put side (incl. SIM-ONLY equity short):** no clean trigger. The strong mega-caps were *recovering/reclaiming* intraday (the opposite of a bounce-to-VWAP-failure); the genuine laggards (COST, WMT, GOOGL, UBER) were *one-way grinds* below VWAP with no bounce back to VWAP to fade (and shorting a grind = the no-chase lesson). No non-extended bounce-to-VWAP-FAIL presented on any leader.
- **Net:** the wider $10k universe added nothing today — a divergent, un-boardable tape where no leader offered a clean non-extended setup. Honest data point: the $10k engine is not a trade-every-day machine; it stands down on genuinely un-boardable days just like the live engine did (live $500 also = no trade).
- **Legal (long/put): no-trade. SIM-only (short/spread): no-trade.** Same outcome as the live account today.
