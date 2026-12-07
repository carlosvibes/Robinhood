# $10,000 Backtest — Results

> **SIM-ONLY. A MODEL, NOT A PROMISE.** Does not touch the live account. Equity shorts and option
> spreads here are modeled with Carlos's sim-only approval (2026-12-07) and remain **OFF live**.
> Read §Caveats before drawing conclusions.

Window **2026-09-08 → 2026-12-04** (63 trading days, 30-min bars). Start equity **$10,000**.
Universe: 18 liquid leaders $10k unlocks (NVDA, MSFT, AAPL, META, AMZN, GOOGL, AVGO, TSLA, AMD,
PLTR, JPM, XOM, UNH, COST, WMT, LLY, V, UBER) + SPY/QQQ/IWM for regime. Rails per `RULESET_10K.md`.

---

## Headline

| Metric | **PDT-constrained** (realistic $10k, <$25k) | **PDT-unconstrained** (>$25k reference) |
|---|---|---|
| Trades (quarter) | **38** | 124 |
| Win rate | 50.0% | 54.8% |
| Total P&L | **+$92.55** | +$221.36 |
| Return (3 mo) | **+0.93%** | +2.21% |
| ~Annualized* | ~**+3.8%** | ~+9.1% |
| Max drawdown | 1.52% | 3.03% |
| Profit factor | 1.23 | 1.19 |
| Avg win / avg loss | +$25.70 / −$20.83 | +$20.00 / −$20.34 |

\*Naive ×4 of a 3-month window — one regime sample, not a forecast.

---

## The three findings that actually matter

**1. The universe thesis is CONFIRMED — the inactivity was capital, not discipline.**
At $10k the engine found a tradeable setup on **62 of 63 days**. At ~$500 those same setups were on
names priced out of the account (that's why the live log shows ~zero trades on chop/trend/rotation
days). *Give the same disciplined engine $10k and it has something clean to do almost every day.*
This is the direct answer to "why are we so inactive" — it's the account size, not the bar.

**2. At $10k, PDT becomes the new binding constraint (not capital).**
$10k is under $25k, so the 3-day-trades-per-5 rule still applies. It **blocked a setup on 24 of the
62 signal days** — and several blocked ones were A+ (e.g. MSFT, GOOGL). So the engine wants to trade
~every day but is capped to ~3/week → ~38 trades/quarter. Removing PDT (crossing $25k, or holding
setups as PDT-free swings) roughly **3×'d the trade count and ~2.4×'d the return** (124 trades /
+2.21%). **The single biggest lever on this strategy's throughput at $10k is the $25k PDT threshold,
not the first $10k itself.**

**3. The edge is modest, and in THIS window it leaned on the SIM-ONLY short side.**

| Side | Trades (base) | Win rate | P&L (base) |
|---|---|---|---|
| Long (live-legal) | 19 | 42.1% | **−$73.46** |
| Short (SIM-ONLY, Phase-2) | 19 | 57.9% | **+$166.01** |

The positive total is carried by **equity shorts, which are gated OFF in the live account.** The
**live-legal long-only** piece was roughly **breakeven-to-negative (−$73)** over this window. The
first-line legal short-exposure (long puts) would capture only *part* of the short P&L (delta ~0.4,
minus premium/theta) and **could not be modeled reliably without option-price history** — so I am
**not** claiming the +$166 as a live-achievable number. Honest read: **in a selloff-skewed quarter,
the live-legal engine at $10k was ~flat; the gains came from a capability (shorting) that isn't
turned on.**

Monthly P&L (base): Sep −$113 · Oct +$151 · Nov +$97 · Dec −$41. Positive in the trending months,
negative in the choppy/adverse ones — consistent with the live experience that this engine needs a
clean directional regime and bleeds in chop.

---

## What this says about the capital decision

- **$10k fixes the activity problem** (setups almost every day) **without touching the quality bar** —
  that part of your frustration is real and capital solves it.
- **But $10k alone is a modest-edge grind** (~+1% to +2% a quarter in this sample), and the live-legal
  (long + puts, no shorting) subset was ~flat in a down-skewed window. Capital buys *participation and
  position size*, not a bigger edge per trade.
- **The throughput ceiling is the $25k PDT line**, not $10k. If the goal is materially more active
  trading, $25k+ (PDT-free) does far more than $10k.
- **Shorting is the biggest performance swing factor** in this window — which is exactly why it's gated.
  If you ever want it live, this backtest is the start of the Phase-2 evidence, not a green light (it's
  a mechanical model on one quarter; the forward paper track is the real test).

None of this changes a single live rail. It's a model to inform *your* call on capital / Phase-2 /
the $25k PDT line — all of which remain yours to decide via a dated `learning.md` row.

---

## Caveats (read these before trusting any number above)
1. **Discretionary rules codified mechanically.** "Clean / non-extended / leader" became fixed
   thresholds (≤1.5% above VWAP, ≤4% day-move, specific 30-min pullback-tag-and-turn). A human
   discretionary read would take some trades this skips and skip some it takes.
2. **30-minute resolution, not tick-faithful.** Entries, stops, and the trail are approximated on
   30-min bars; real fills differ. Mechanical trailing at 30-min likely *understates* a discretionary
   trader's management (many longs exited flat/−0.5R that a human might have held or cut better).
3. **VWAP computed from 30-min typical price** (server uses finer bars) — a coarser VWAP.
4. **Options (puts/spreads) NOT reliably modeled** — no option-price history. Put/spread P&L is
   omitted from the headline; only the clean equity-short P&L is shown, and it is sim-only.
5. **One 3-month regime sample** (ended selloff-heavy); past ≠ future; 38 trades is a small sample.
6. **PDT modeled in sequencing** (≤3/rolling-5), the realistic <$25k case.

Reproduce: `python3 sim_10k/backtest.py` (reads cached 30-min data). Blotter: `blotter_base.csv`.
Forward validation accrues in `paper_ledger_10k.md`.
