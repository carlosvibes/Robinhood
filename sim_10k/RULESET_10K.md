# $10,000 Account — Simulation Ruleset

> **SIM-ONLY. THIS IS A MODEL. IT DOES NOT GOVERN THE LIVE ACCOUNT.**
> The live Agentic account **609021910** continues to trade under the real `learning.md` rails
> (EQUITY-FIRST pivot 2026-10-22 + Activity Expansion 2026-11-20) with ~$500 of capital.
> Nothing in this file is active in the live account. In particular, **equity shorting (Phase-2 gate)
> and multi-leg option spreads remain OFF live** — Carlos approved them **only for this simulation**
> on 2026-12-07. Turning either on in the live account requires a separate dated `learning.md` row.

Authored 2026-12-07 at Carlos's request ("model how well this bot can trade when given $10,000"),
scope approved: **both** a 3-month historical backtest + a forward paper track; rails = **proposed
scaling + modeled Phase-2 shorts & option spreads**.

---

## 1. The core thesis being tested

At ~$500 the binding constraint was **never the entry-quality bar** — it was the **affordable
universe**. Most clean setups in the live log (Tue 12/01 runaway leaders, Wed 12/02 value rotation,
the IWM relative-strength name on Fri/Mon at ~$275) were on names **priced out of a $500 account**.

The hypothesis: **$10k widens the tradeable universe and lets the SAME disciplined engine act on
setups it is currently forced to skip** — i.e. more participation *without* lowering the RR/quality
bar. The backtest + paper track measure whether that hypothesis holds and roughly how well.

What $10k does **not** change:
- The entry-quality bar (clean, non-extended, confirmed) and **RR ≥ 1.5 HARD** — unchanged.
- ~~**PDT still binds.**~~ **UPDATED 2026-12-07: PDT no longer binds.** The federal $25k Pattern Day
  Trader rule was eliminated effective 2026-06-04 (FINRA Rule 4210 amendment) and removed from our live
  rails 2026-12-07. There is no 3-day-trades-per-5 cap. (Residual: a broker may impose house limits
  during the phase-in through 2027-10-20 — watch `review_equity_order` `order_checks`.) The sim's
  uncapped scenario is therefore the realistic one.
- No 0DTE. Ever. (Standing ban, not a capital gate.)
- Flat intraday day-trades by 15:50 ET.

---

## 2. Capital rails @ $10,000 (scaled by % of equity, not 20×'d in raw dollars)

| Rail | Live ~$500 | **Sim $10,000** | Notes |
|---|---|---|---|
| Standard (B) risk / trade | ~$1.25–2.50 | **~$50–100 (0.5–1.0%)** | risk = entry → stop distance × shares |
| A+ concentration risk | up to ~$5 | **up to ~$150–200 (1.5–2.0%)** | reserved for a true A setup |
| Max position notional (B) | ≤ ~$125 | **≤ ~$2,500 (25%)** | the big unlock: full liquid-leader universe |
| Max position notional (A+) | ~$250 | **~$4,000 (40%)** | single concentrated A only |
| Options premium / position | $25–100 | **$200–800** | no longer "priced out at $100" |
| Max concurrent option positions | 1 | **2–3** | |
| Max concurrent swings | 3 | **4–5** | |
| Cash reserve (floor) | ≥ ~$200 | **≥ ~$2,500 (25%)** | |
| PDT | ~~3/5~~ none | **none (rule eliminated 2026-06-04)** | no day-trade count cap; watch broker alerts |
| Universe price ceiling | ~$125 whole-share | **none (sizing-bound only)** | NVDA/MSFT/META/AVGO/etc. now affordable |

Position sizing is **risk-first**: shares = floor( risk$ / (entry − stop) ), then capped by max notional
and reserve. Whole shares get a resting GTC stop; fractional = attended market stop (same as live).

---

## 3. Strategy models being simulated

### 3A. LONG (primary engine — unchanged logic, wider universe)
- **Regime gate**: SPY **and** QQQ both decisively > session VWAP on a higher-low (coincident confirm).
- **Candidate**: a liquid leader that is green & > VWAP, **non-extended** (not already vertical/parabolic),
  that **pulls back to rising VWAP and holds** (higher low on the pullback).
- **Entry**: marketable limit on the hold/turn-up off rising VWAP.
- **Stop**: under the pullback low (and under VWAP).
- **Target / management**: define target at **RR ≥ 1.5**; **scale half at ~+1R**, trail the rest under
  rising VWAP / structure. Bank it.
- Long-only-above-VWAP intraday.

### 3B. LONG PUTS (first-line short-exposure, unchanged logic, wider/cheaper universe)
- **Regime**: SPY & QQQ < VWAP (risk-off), **NOT an already-crashed/extended index** (no chasing the hole).
- **Trigger**: a clean **NON-extended** liquid name **bounces to VWAP and FAILS** (lower high, rolls back under).
- **Instrument**: long put, |delta| ≥ 0.30, 3–20 DTE, **NO 0DTE**, premium per the $10k options budget.
- Managed to target/invalidation; a full-premium loss still counts against daily/weekly halts.

### 3C. EQUITY SHORTS — **SIM-ONLY (Phase-2 modeled)**
- Same *structure* as the put trigger (bounce-to-VWAP-failure on a clean non-extended name in a risk-off
  regime), expressed as a **short of the underlying** with a resting buy-stop above the failed VWAP retest.
- RR ≥ 1.5; scale half + trail the buy-stop down.
- **Modeled only.** Shorting is gated OFF live (Phase-2 sample gate, independent of capital).

### 3D. OPTION SPREADS — **SIM-ONLY (Level-3 modeled)**
- Debit verticals (call debit spread for a long lean, put debit spread for a short lean) to cap premium
  and define risk, where a single long option would be too expensive or too theta-exposed.
- **Modeled only.** Spreads need an **options Level-3 upgrade** (account is Level-2) AND a dated approval
  before they could ever run live.

---

## 4. Loss rails (scaled, same % discipline as live)
- Daily stop: halt new entries after ~**−3R** on the day (≈ −$150–300 depending on mix).
- Weekly stop: reassess after a bad week; a full-premium option loss triggers a reassessment.
- 3-consecutive-loss → stand down for the session.
- These are modeled in the backtest's sequencing (the engine stops taking trades once a daily/streak
  rail trips).

---

## 5. Backtest method & honesty caveats
- **Window**: ~3 months ending 2026-12-05 (last completed session before the sim).
- **Resolution**: daily bars for regime + candidate screening; **30-minute** intraday bars + server-computed
  VWAP for entry/exit simulation on screened candidate-days (keeps the fetch tractable while preserving the
  VWAP mechanic that is the heart of the edge).
- **Universe**: ~18 liquid leaders $10k unlocks + SPY/QQQ/IWM for regime (listed in `backtest.py`).
- **Costs**: commission-free (RH); slippage modeled as a small haircut on entries/stops.
- **Options approximation**: puts/spreads are approximated from the underlying move × assumed delta minus a
  theta/premium haircut — there is **no option-price history** in the backtest, so option P&L is an estimate,
  not a fill-accurate result.
- **Caveats** (stated plainly in every results file):
  1. Discretionary rules ("clean", "non-extended") are **codified mechanically** → modeling error.
  2. 30-min resolution is **not tick-faithful** → entries/stops are approximations.
  3. A 3-month window is **one regime sample**; past ≠ future.
  4. Option legs are estimated, not fill-accurate.
  5. PDT 3/5 is enforced in sequencing, which caps intraday trade count.
- The **forward paper track** (`paper_ledger_10k.md`), run by the same decision engine used live each pulse
  at $10k notional, is the faithful validation and accumulates over time.
