# $10,000 Backtest — Results

> **SIM-ONLY. A MODEL, NOT A PROMISE.** Does not touch the live account. Equity shorts and option
> spreads here are modeled with Carlos's sim-only approval (2026-12-07) and remain **OFF live**.
> Read §Caveats before drawing conclusions.

Window **2026-09-08 → 2026-12-04** (63 trading days, 30-min bars). Start equity **$10,000**.
Universe: 18 liquid leaders $10k unlocks (NVDA, MSFT, AAPL, META, AMZN, GOOGL, AVGO, TSLA, AMD,
PLTR, JPM, XOM, UNH, COST, WMT, LLY, V, UBER) + SPY/QQQ/IWM for regime. Rails per `RULESET_10K.md`.

---

## Headline

> **RE-HEADLINED 2026-12-07:** the federal $25k Pattern Day Trader rule was **eliminated effective
> 2026-06-04** (SEC-approved FINRA Rule 4210 amendment), and we removed the "PDT 3/5" cap from our live
> rails that same day. So the **no-day-trade-cap column is now the realistic case**; the 3/week-capped
> column is kept only as a historical reference. (Caveat: brokers may phase in through 2027-10-20 and
> set house limits, so Robinhood *could* still restrict — confirmed via `review_equity_order` alerts.)

| Metric | **No day-trade cap** (realistic — PDT eliminated) | 3/week cap (historical reference) |
|---|---|---|
| Trades (quarter) | **124** | 38 |
| Win rate | **54.8%** | 50.0% |
| Total P&L | **+$221.36** | +$92.55 |
| Return (3 mo) | **+2.21%** | +0.93% |
| ~Annualized* | ~**+9.1%** | ~+3.8% |
| Max drawdown | **3.03%** | 1.52% |
| Profit factor | **1.19** | 1.23 |
| Avg win / avg loss | **+$20.00 / −$20.34** | +$25.70 / −$20.83 |

\*Naive ×4 of a 3-month window — one regime sample, not a forecast.

---

## The three findings that actually matter

**1. The universe thesis is CONFIRMED — the inactivity was capital, not discipline.**
At $10k the engine found a tradeable setup on **62 of 63 days**. At ~$500 those same setups were on
names priced out of the account (that's why the live log shows ~zero trades on chop/trend/rotation
days). *Give the same disciplined engine $10k and it has something clean to do almost every day.*
This is the direct answer to "why are we so inactive" — it's the account size, not the bar.

**2. PDT is NO LONGER a constraint (rule eliminated 2026-06-04) — this is the big update.**
The original run modeled PDT as binding and it **blocked a setup on 24 of the 62 signal days** (several
A+, e.g. MSFT, GOOGL), capping the engine to ~38 trades/quarter / +0.93%. **But the $25k PDT rule was
eliminated effective 2026-06-04**, and we removed the 3/5 cap from our live rails on 2026-12-07. So the
realistic case is the **uncapped one: 124 trades / +2.21%** — roughly **3× the trade count and ~2.4×
the return** of the capped version. The engine found a setup on 62 of 63 days and can now actually
*take* them. (Residual caveat: a broker may still impose house day-trade/margin limits during the
phase-in through 2027-10-20 — we watch `review_equity_order` `order_checks` for any such alert.) Net:
**the throughput ceiling that looked like "the $25k line" has simply been removed for everyone.**

**3. The edge is modest, and in THIS window it leaned on the SIM-ONLY short side.**

| Side | Trades (realistic, uncapped) | Win rate | P&L |
|---|---|---|---|
| Long (live-legal) | 67 | 53.7% | **−$92.71** |
| Short (SIM-ONLY, Phase-2) | 57 | 56.1% | **+$314.07** |

The positive total is carried by **equity shorts, which are gated OFF in the live account.** The
**live-legal long-only** piece was roughly **breakeven-to-negative (−$93)** over this window. The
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
- **The old throughput ceiling (the $25k PDT line) is gone** — the rule was eliminated 2026-06-04, so
  the uncapped ~124-trade/quarter cadence is available at $10k (and even at the current ~$500, subject
  to any broker house limit). Activity is no longer rate-limited by PDT; it's limited only by how many
  clean setups the universe presents — which is where capital (a wider affordable universe) still helps.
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
6. **PDT**: the harness still computes both scenarios, but the federal rule was eliminated 2026-06-04,
   so the **uncapped run is the realistic headline** and the ≤3/rolling-5 run is kept only as a
   historical reference (a broker house limit during the phase-in through 2027-10-20 remains possible).

Reproduce: `python3 sim_10k/backtest.py` (reads cached 30-min data). Blotter: `blotter_base.csv`.
Forward validation accrues in `paper_ledger_10k.md`.
