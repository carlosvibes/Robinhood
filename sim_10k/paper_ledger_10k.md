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
| 2026-12-08 (close) | ~$10,018.50 | ~+$18.50 (MSFT long, est.) | ~+0.19% |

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

### 2026-12-08 (Tue) — $10k engine: 1 paper long (MSFT), ~+$18.50 est. | live $500: 0 trades
Green up-day via a whippy 3-flip chop (open pop -> dead-cat fade -> 2nd VWAP reclaim ~12:30 ET that held into the close). Ran today's 30-min leader data through the harness long-trigger (sim_10k/backtest.py logic), session VWAP computed from the 30-min bars.
- **Regime / long window:** SPY+QQQ were <VWAP in the morning (dead-cat), reclaimed ~12:30 ET (17:30Z) and held >VWAP into the close -> long-regime confirmed for the afternoon.
- **Trigger ~12:30 ET (17:30Z bar):** a valid pullback-to-rising-VWAP tag-and-turn fired (prior bar tagged near rising VWAP, confirming bar closed above prior-bar high, SPY+QQQ coincident >VWAP). It fired on BOTH:
  - **QQQ (fractional — the ONLY $500-affordable expression):** entry ~649.45; QQQ then chopped 649.4->650.6->closed 649.96 = **~BREAKEVEN**. (Matches the live discretionary pass — correctly judged low-conviction chop.)
  - **MSFT (whole-share leader ~$472 — PRICED OUT of the $500 account, tradeable at $10k):** entry ~472.55, stop ~469.35 (min of prior-bar low / VWAP; ~$3.20 risk/sh). Ran to HOD ~477.45; scale half at +1R (~475.75) then trail; 2nd half exit ~476.76 (close, flat-by-15:50). Blended ~+$3.70/sh.
  - **Sizing @ $10k:** 0.75% risk = $75 but NOTIONAL-capped at 25% ($2,500) -> 5 sh MSFT ($2,363). 5 sh x ~+$3.70 = **~+$18.50** (+0.19% on $10k). (Risk was only ~$16/0.16% because the $472 price notional-caps share count — honest: even $10k holds just 5 sh of a $472 name at 25%.)
- **Legal vs sim:** both legs are **LONG = live-legal** (no shorts/spreads today). The live $500 account's only legal+affordable expression (QQQ fractional) was ~breakeven; the entire uplift came from the **priced-out leader MSFT**.
- **KEY LESSON (day 2):** today's $10k edge was **leader selection from the wider universe** — same trigger, same time, but the $10k engine rides MSFT (trended clean to HOD) while the $500 account is stuck with the index proxy that chopped. Concrete instance of "capital widens the affordable universe, not the per-trade edge bar."
- **Caveats:** 30-min resolution (not tick-faithful); session VWAP from 30-min typical price; notional-capped sizing; ~+$18.50 is an estimate, not a fill. No shorts/spreads triggered (risk-off side N/A on a green day).

Running paper P&L: **+$18.50 / +0.19%** over 2 sessions (12/07 flat, 12/08 +$18.50). Live $500 engine over the same 2 days: 0 trades, $0.
