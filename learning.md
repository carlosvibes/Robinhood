# Learning Log

This is where the system gets better. `trade_ledger.md` records *what happened*; this file works out *what it means* and *what to change*.

Read this file at the start of every session, before looking at a single chart. The purpose is that today's session starts with everything previous sessions figured out, instead of rediscovering the same lessons at the same cost.

## Ground rules for this file

**Be specific or don't write it.** "Be more patient" is not a lesson, it's a mood. "Three of four ORB losses came from entering before the breakout candle closed" is a lesson, because it names something changeable.

**Separate decision quality from outcome.** A trade taken correctly that lost money is a good trade with a bad outcome. A trade taken off-plan that made money is a bad trade with a lucky outcome — and it's more dangerous, because it rewards the wrong behavior. Grade the process.

**Respect sample size.** Below ~30 trades per strategy, results are mostly noise. Saying "too few trades to conclude anything" is real analysis and preferable to inventing a pattern in five data points. Note the trend, wait for the sample.

**Report losing setups plainly**, including the ones Carlos was most enthusiastic about. If congressional-disclosure-flagged names underperform, say so with the numbers. Suppressing an unwelcome finding is the one failure mode that makes this whole file worthless.

**Propose strategy changes freely. Never change the risk rails.** Position sizing, loss limits, phase gates, and the flat-by-close rule are Carlos's decision alone. Propose, show the math, wait for approval.

---

## Platform notes

Verified 2026-08-26 by direct API test against the live account. Re-verify if the connector changes or an assumption here ever contradicts observed behavior.

| # | Question | Answer |
|---|---|---|
| 1 | Intraday bar granularity | 15second, 30second, minute, 5minute, 10minute, 30minute, hour, 4hour — OHLCV with volume. The 1-min bar is named `minute`. |
| 2 | Order types | market, limit, stop_market, stop_limit |
| 3 | Stop-market available? | Yes — use it for all resting stops |
| 4 | Stops on fractional shares? | **No.** Fractional = market orders, regular hours only → whole shares |
| 5 | Account type | **limited_margin** — proceeds available immediately, no settlement delay, no good-faith violation risk |
| 6 | Settlement | Immediate under limited margin |
| 7 | Day trades counted post-June-2026? | Not directly exposed — `review_equity_order` returns a PDT alert if it applies. Log the first occurrence here. |
| 8 | Intraday volume history for RVOL | Yes, and the scanner computes `FILTER_TYPE_RELATIVE_VOLUME` natively |
| 9 | OCO / bracket orders? | **No** — cancel-before-exit sequence required |
| 10 | Level 2 depth | Yes, `get_equity_price_book`, max 4 symbols per call |
| 11 | Server-side indicators | ema, sma, rsi, macd, vwap, atr, bollinger, adx, williams_r, cci, mfi, roc, momentum, supertrend, obv, donchian, pivot_points |
| 12 | Idempotency | `ref_id` UUID on `place_equity_order`, deduplicated upstream |
| 13 | Extended-hours stops | Not supported — regular hours only |

**2026-08-26 evening systems check (remote Claude Code session, market closed):**
- `get_accounts` → Agentic account ••••1910 visible, type `limited_margin`, agentic access confirmed.
- `get_portfolio` → total value $100.00, cash $100.00, buying power $100.00 ($100 deposit pending).
- SPY quote returned with fresh after-hours timestamp; 9-EMA and VWAP on 5-minute bars both computed server-side without error.
- Phase 1 scanner created and saved: **scan_id `18b098e0-d0df-4f6e-beb1-f60a7987243a`**, title "Phase 1 Day Trader Universe", all five SKILL.md filters applied verbatim. Returned 7 names after hours (ITUB, NAT, LEG, RXST, LTRX, MBI, UNCY) — reuse this scan_id with `run_scan`; do not recreate it.
- `get_equity_price_book` on ITUB → endpoint works, book empty because market closed.

**2026-08-27 ~12:05pm ET market-hours verification (live session):**
- All four blocking checks passed: STATUS ACTIVE, broker flat (0 positions, 0 orders, matches ledger), buying power $100.00, normal session 9:30–16:00 ET → flatten 15:50 ET. Local clock matches market time.
- Saved scan runs during market hours and returned 1 name at 12:05pm (XHLD, RVOL 3.66) → the RVOL filter is not structurally empty intraday. Note: it compares cumulative day volume to a full-day 30-day average with no time-of-day normalization, so mid-day it under-counts and morning scans will be tighter still — treat a low candidate count as expected, but re-check against a known hot name before ever concluding "no candidates" on a day with obvious movers.
- L2 book verified live: full depth ladder on XHLD. **Spread check works and immediately earned its keep** — XHLD bid 9.40 / ask 9.59, spread $0.19 ≈ 2.0% of price vs the ~$0.014 limit → not tradeable despite passing every scanner filter. Wide spreads on thin $5–$10 movers may be common; expect the spread gate to reject a large share of scanner hits.
- Platform notes table rows 1–13: all consistent with today's observations. Nothing to correct.

### To fill in from live trading

| # | Question | Answer | Date |
|---|---|---|---|
| 14 | Typical observed round-trip spread cost at Phase 1 size | Trade #1 ROIV: spread ~$0.03-0.04 (0.08-0.10%) on a liquid large-cap — trivial vs the $5-10 junk (0.3-5%). Fractional large-caps ~eliminate spread cost. | 2026-09-08 |
| 15 | Average slippage vs the reference quote on marketable/dollar-market orders | Trade #1 ROIV: BUY filled 40.9743 vs ask ~41.01 (POSITIVE ~+$0.036/sh); SELL filled 41.9313 vs bid ~41.84 (POSITIVE ~+$0.09/sh). Fractional dollar-market orders filled AT or BETTER than quote on this liquid name — negligible/favorable slippage. | 2026-09-08 |
| 16 | Has a PDT alert ever appeared on `review_equity_order`? | No. order_checks empty on the $10 test preview, the $21/$20 ROIV buy, and prior. No PDT/halt/BP alerts on fractional large-cap orders so far. | 2026-09-08 |

---

## Running performance

Update after every closed trade. Recompute the aggregates weekly.

### Overall

| Metric | Value |
|---|---|
| Total closed trades | 3 |
| Win rate | 33% (1/3) — n=3, not significant |
| Average win ($) | +$0.47 |
| Average loss ($) | -$0.105 (KR -0.18, S -0.03) |
| Average R multiple | +0.367R/trade (ROIV +2.0R, KR -0.73R, S -0.17R) |
| Expectancy per trade ($) | +$0.087 (n=3) = net +$0.26 / 3. POSITIVE. (0.333*0.47)-(0.667*0.105). |
| Largest win / largest loss | +$0.47 (ROIV) / -$0.18 (KR) |
| Max drawdown from peak equity | ~$0.21 realized (KR+S); peak $100.47 -> $100.26 |
| Current phase | 1 (3/20 closed trades toward Phase 2 gate) |
| Broker reconciliation | EXACT as of 2026-09-14 (get_pnl_trade_history: ROIV +0.47, KR -0.18, S -0.03) |

Expectancy is the number that matters most:

```
expectancy = (win_rate * avg_win) - (loss_rate * avg_loss)
```

A positive expectancy means the system makes money over enough repetitions. A high win rate with negative expectancy means winners are too small relative to losers — that's a target-and-stop problem, not a setup-selection problem, and it's fixed differently.

### By strategy

| Strategy | Trades | Win rate | Avg R | Expectancy | Verdict |
|---|---|---|---|---|---|
| Opening Range Breakout | 0 | — | — | — | insufficient data |
| Momentum / Bull Flag | 0 | — | — | — | insufficient data |
| Breakout from Consolidation | 0 | — | — | — | insufficient data |
| VWAP Reclaim | 1 | 0% (0/1) | -0.73R | -$0.18 | KR 9/11 failed the breakout retest; n=1 |
| Momentum/Bull Flag (ROIV 9/8) | 1 | 100% (1/1) | +2.0R | +$0.47 | ROIV win; n=1 |

Also worth cutting the data by whether price was above VWAP at entry, since that's a filter the system applies to every trade and its value should be measurable.

MA crossover is confirmation only, not a standalone strategy — it has no row here by design. Scalping is banned in Phase 1. If either appears in the ledger as a trade's strategy, that is a rail breach and belongs in the incident log.

### By time of day

| Window | Trades | Win rate | Net P&L | Verdict |
|---|---|---|---|---|
| 09:45–10:30 | 0 | — | — | — |
| 10:30–11:30 | 0 | — | — | — |
| 11:30–14:00 | 0 | — | — | — |
| 14:00–15:45 | 0 | — | — | — |

Time-of-day is often the highest-value cut in this whole file. If a window is consistently negative, the cheapest possible improvement is to stop trading it — no new skill required, just subtraction.

---

## Per-trade lessons

Append after every closed trade.

```
### Trade #[N] — [TICKER] — [YYYY-MM-DD] — [+/-$X.XX, X.XR]

Expected:     [what the thesis predicted]
Happened:     [what the price actually did]
Gap:          [where expectation and reality diverged, and why]
Decision grade: [good process / bad process — independent of P&L]
Lesson:       [one specific, actionable sentence]
Repeat of:    [a previous trade number if this is the same mistake again — repeats are
               the highest-priority signal in this file]
```

### Trade #1 — ROIV — 2026-09-08 — +$0.47, +2.0R (WIN)
Expected:     Semis/AI complex broadly bid (relative-strength tailwind). ROIV +18% on
              a catalyst, clean intraday uptrend (higher-lows above VWAP), coiling in
              a bull flag under the 41.35 OR-high. Early flag entry -> continuation to
              a 42.40 measured-move target.
Happened:     Entered 40.9743 ($20 fractional). Immediately faded to ~40.81 (scary
              VWAP retest) — held above VWAP + stop. Reclaimed 41.0, BROKE 41.35 on
              the 3rd test, ran to ~41.93. Banked +2.0R into strength as momentum
              decelerated near the target (exit 41.9313), didn't round-trip.
Gap:          Minor: the FIRST entry attempt (pre-ROIV, on INTC) was aborted correctly
              — I'd committed to an INTC entry on an UNCONFIRMED intra-bar VWAP pop
              that then failed; the fresh-quote-before-place step caught it, no fill.
              Fixed the trigger to require a confirmed hold. ROIV was the disciplined
              re-attempt on a genuinely confirmed trend.
Decision grade: GOOD PROCESS. Instrument (liquid large-cap, 0.10% spread, via
              fractional) + thesis (relative-strength + flag) + early entry + not
              getting shaken on the VWAP retest + trailing + banking into strength.
Lesson:       (1) FRACTIONAL LARGE-CAPS WORK — the universe unlock produced a clean
              +2R on day one; large-cap spreads/slippage are negligible/favorable
              (filled at-or-better both ways). (2) A CONFIRMED trend (multiple
              higher-lows holding VWAP) is tradeable early; an UNCONFIRMED intra-bar
              pop (INTC) is not — require the hold. (3) Banking into strength near
              target on decelerating momentum beat hoping for the last $0.25 to 42.40.
Repeat of:    n/a (first trade).

REFINEMENT RAISED (2026-09-08) — DECISION: Carlos likes it, DEFERRED to Phase 2 /
  larger funds ("once we have a couple more successful trades... and maybe when we
  move on to phase 2, once we have good momentum and a lot more funds"). Do NOT
  apply now. Revisit at the Phase 2 gate. Detail retained below.
  Carlos asked, watching ROIV keep rising past our 41.9313 exit: "shouldn't we
  have set a stop loss instead of selling directly?" Honest answer: ROIV was only
  ~+$0.31/sh (~0.75%) higher at ~2:40pm and chopped to get there — a trailing stop
  left below price would likely have been tagged on a pullback for LESS than we
  banked, AND fractional positions have NO resting stop (a "trailing stop" is me
  manually watching, can't set-and-walk). But his instinct points at a real upgrade:
  SCALE-OUT. Sell a portion into strength (lock the guaranteed win), keep a RUNNER
  behind a trailing manual-stop so a continuation is still captured; if it reverses,
  most of the gain is already banked. Captures upside without betting the whole win
  on the continuation. Costs: two sell orders (order-cap/PDT bookkeeping), a smaller
  locked base, more attention per trade. Proposed only after we have more trades to
  judge whether continuations are frequent enough to pay for it. Awaiting his
  greenlight to add to the trend-follow playbook.

EOD LESSON (2026-09-08): On a STRONG TREND DAY the movers run early and stay
  extended all session — after the morning window, "the market is up big" does NOT
  mean there's something to buy; it means everything liquid is already stretched
  from VWAP and chasing = the worst RR. 5 afternoon scans found no clean
  non-extended re-entry. Correct play was to bank the one clean morning trade and
  stop. Ending green on 1 good trade > forcing a marginal 2nd. Do not confuse a
  busy tape with opportunity.

---

## Weekly review

```
### Week of [YYYY-MM-DD]

Trades: N | Net P&L: $X.XX (X.X%) | Equity: $XXX.XX

What worked:
What didn't:
Repeated mistakes:      [same error twice or more — fix these first]
Strategy performance:   [which setups earned their place, which didn't]

**Phase gate check**:
  Closed trades:    N / 20 required for Phase 2
  Expectancy:       $ (must be positive)
  Recommendation:   hold at Phase 1 / request advance
```

---

## PROPOSED — NOT ACTIVE

Everything in this section is a suggestion awaiting approval. **Nothing here is a rule.** A proposal becomes active only when a dated row naming Carlos as approver appears in the Changelog at the bottom of this file — not when it is written here, not when it sounds sensible, not when a later session reads it and agrees with it.

This distinction is load-bearing. Without it, rails drift over a month with no single moment where a rule was broken.

```
### [YYYY-MM-DD] — [Short title]
Change:           [exactly what would change]
Evidence:         [specific trade numbers and figures from the ledger]
Expected effect:  [what should improve, and how you'd measure it]
Touches a rail?:  yes/no  [position sizing, loss limits, phase gates, flat-by-close,
                   universe filter = rails. These need explicit approval and are
                   never adopted on the agent's own judgment.]
Status:           AWAITING APPROVAL
```

---

## Open questions

Things worth resolving that aren't answerable yet. Keeping them visible prevents the same uncertainty from silently costing money over and over.

- Does `FILTER_TYPE_RELATIVE_VOLUME` at interval 1d normalize for time of day? If not, the morning scan returns empty for a reason unrelated to the market — verify mid-morning against a name known to be running hot.
- What is the realistic average spread cost per round trip at this position size?
- Does relative volume above 2x actually predict follow-through, or is it just noise at this universe size?
- Does the VWAP filter earn its keep? Track how many passed-on setups would have worked — if it's blocking more winners than losers, that's a Changelog conversation.
- Does the 10M float minimum cost more in missed movers than it saves in avoided halts? Hard to measure by construction, since avoided halts are invisible. Note any halt observed in a name the filter excluded.

---

## Changelog

Every change to the strategy or rails, with date, reason, and who approved it. Without this, six months from now nobody can tell whether an improvement helped or hurt.

| Date | Change | Reason | Approved by |
|---|---|---|---|
| | Initial system | — | Carlos |
| 2026-12-15 | **PUT SIDE ACTIVATED AS THE PRIMARY LIVE RISK-OFF EXPRESSION (defined-risk long puts) — APPROVED ("yes i approve").** Context: the 6-session forward $10k paper track (12/07->12/14) plus the live week make one thing unambiguous — the only MEASURED positive edge is the SHORT / risk-off side (SIM-only shorts net ~+$156.05 over the sample; the live-legal LONG legs net ~-$24.70), and the live long-only EQUITY engine structurally SITS OUT every risk-off/failed-rally day (Thu 12/10 -2.9%, Wed 12/09 distribution, Mon 12/14 bull-trap reversal). On those days I repeatedly stood the live account down, coding each decline as "already extended / index puts priced out" — while long puts had ALREADY been a sanctioned "first-line red-day expression" since 2026-11-20 but went effectively UNUSED. Carlos, after the feasibility discussion (12/10-12/11) and seeing the paper track, approved activating the put side as the lowest-risk first step toward expressing the short side live. **WHAT THIS CHANGES (3 things, all within existing instruments):** (1) **ELEVATE long puts from "opportunistic/first-line" to the PRIMARY live expression on a CONFIRMED broad risk-off or failed-rally/reversal day** — regime-check-first: SPY AND QQQ coincident BELOW VWAP, OR a green open that decisively reverses and loses VWAP (the 12/14 pattern). On such a day, actively HUNT a qualifying put instead of standing down for lack of an equity vehicle. (2) **EXPLICIT TRIGGER = the live mirror of the paper short that is working — a BOUNCE-TO-VWAP-FAILURE:** a liquid name bounces up toward VWAP from below and ROLLS OVER (completed 5m close back under VWAP / under the bounce low, with volume), OR a clean NON-extended fresh breakdown of a defined support. **This explicitly CORRECTS my repeated over-caution:** the bounce-to-VWAP-fail RETEST *is* a non-extended entry, NOT "chasing a mature move" — declining it on risk-off days was leaving the one expressible edge on the table. Still BANNED: buying a put into a name/index already crashed far below VWAP with no retest (that remains a real chase). (3) **INDEX/SECTOR-ETF PUTS (SPY/QQQ/IWM/sector ETFs) are now PERMITTED** where a contract fits the rails, not only single names — removes the artificial single-name lean so a broad risk-off day can be expressed directly on the index that is actually failing. **RAILS UNCHANGED + FIRM (a long put is DEFINED-RISK = premium is the max loss):** $25-100 premium cap, |delta|>=0.30 (no lottery tickets), 3-20 DTE, NO 0DTE, MAX 1 open, review_option_order (preview) FIRST, penny-tight option spread, RR>=1.5 + defined target, scale-half at the target + trail the rest, flat intraday by 15:50. A full-premium put loss (~$100) still trips the daily (~1%E) + weekly (~2.5%E) halts -> it is a DELIBERATE occasional bet, one at a time, reassess after a full loss. **COUNTERWEIGHT LINE (my call, encoded not buried):** this ACTIVATES an EXISTING defined-risk tool for a regime it was already meant for — it does NOT raise the premium cap, does NOT add capital, does NOT enable equity shorting (**Phase-2 gate STAYS SHUT, ~8/20**) or spreads (**no option_level_3 — single-leg long puts ONLY**), and loosens NO loss rail, so the MAXIMUM loss per day/week is exactly what it was. **HONEST CAVEAT (so expectations are set):** at ~$500 equity with the $100 premium cap + >=~$200 reserve + |delta|>=0.30 + NO-0DTE, affordable QUALIFYING puts will STILL frequently be unavailable — index puts (SPY ~$700 / QQQ ~$635) and high-priced leaders almost never fit $100 at >=0.30 delta without going 0DTE (banned), so in practice this mostly reaches cheaper liquid underlyings and will MISS many risk-off days on affordability alone. This is therefore a PARTIAL unlock of the risk-off side; the fuller fix (a premium-cap raise, and/or capital, and/or Phase-2 equity shorting) remains a SEPARATE future Carlos decision, explicitly NOT enacted here. The first live put is also the FIRST live option/day-trade since the PDT-cap removal (2026-12-07) -> on its preview note any review_option_order/review_equity_order order_checks broker day-trade/margin/PDT alert and LOG it (platform-notes). **UNCHANGED NEVERS/RAILS:** long-only-above-VWAP for intraday SHARES (unchanged — puts are now the sanctioned DOWNSIDE tool, shares stay long-only); equity-scaled sizing (std ~0.25-0.5%/A+ up to ~1%); up to 3 concurrent swings; NO equity shorting (Phase-2 ~8/20); NO spreads/multi-leg; NO 0DTE; RR>=1.5 HARD; no-chase; >=~$200 absolute cash reserve; daily/weekly/3-consecutive-loss halts; flat day-trades 15:50; NO PDT cap (watch order_checks); NEVER 527546030; public data only; branch claude/robinhood-skill-setup-h2ytvn; mandated commit footer. | Six sessions of forward paper data + the live week proved the account's only measured edge is the risk-off side it structurally cannot board as a long-only equity engine, and that I was over-declining the one legal expression (defined-risk puts) as "chasing." Activating the already-sanctioned long put as the PRIMARY risk-off expression — with the concrete bounce-to-VWAP-fail trigger and index-ETF puts permitted — lets the account finally participate on down days at DEFINED risk, with every loss rail held fixed and the cap/capital/equity-shorting levers honestly left for a later, separate decision. | Carlos (chat, 2026-12-15) — "yes i approve" |
| 2026-12-07 | **PDT 3/5 FREQUENCY CAP REMOVED — the federal $25k Pattern Day Trader rule was ELIMINATED (verified). APPROVED ("yes, update learning.md").** Carlos asked why we still follow the $25k/PDT rule; I verified against sources (secondary — could not reach the FINRA/SEC primary notice directly): the SEC approved an amendment to **FINRA Rule 4210 on 2026-04-14, effective 2026-06-04**; FINRA Regulatory Notice 26-10 states the new intraday-margin standards "replace in their entirety" the old day-trading margin requirements — removing BOTH the **$25,000 minimum equity** AND the **four-day-trades-in-five-business-days count** and the pattern-day-trader designation, replaced by a deficit-based intraday-margin framework (de minimis exemption ~<5% of equity or $1,000). **WHAT THIS CHANGES:** the hard **"PDT 3 day-trades / rolling 5 business days" cap is REMOVED from all live rails.** We no longer self-limit intraday round-trips to 3/week. **REPLACED WITH:** no fixed day-trade count — instead (1) rely on `review_equity_order` `order_checks` to surface any RESIDUAL broker-side restriction, because brokers may PHASE IN the change through **2027-10-20** and may set their own house limits, so Robinhood could still apply a day-trade/margin limit on 609021910; if a PDT or intraday-margin alert EVER appears on a preview, LOG it (platform-notes table) and RESPECT it; (2) avoid creating an intraday margin DEFICIT on the limited_margin account (the new framework's actual governor); (3) the **cash reserve + daily/weekly/3-consecutive-loss halts remain the real risk governors** and are UNCHANGED. **COUNTERWEIGHT NOTE (my call, encoded not buried):** this relaxes a FREQUENCY rail, NOT a risk rail — every trade is still RR>=1.5-gated and risk-sized, and the daily (~1%E) / weekly (~2.5%E) / 3-consecutive-loss halts still cap total damage, so the MAXIMUM loss per day/week is exactly what it was; more shots on goal, same damage ceiling. The only honest caveat is that more frequent trading can reach the daily/weekly halt faster on a bad day — which is the halt doing its job, not a new risk. **STILL SHUT / UNCHANGED (this row touches ONLY the PDT cap):** NO equity shorting (Phase-2 gate: 20 closed + +EV + Carlos's dated OK; ~8/20) STAYS SHUT; NO 0DTE; defined-risk LONG options only live ($25-100 premium / |delta|>=0.30 / 3-20 DTE / max 1 open / review first); long-only-above-VWAP intraday; RR>=1.5 HARD + ATR% floor ~0.3%; regime-check-first; no-chase; scale-half + trail; equity-scaled sizing (std ~0.25-0.5%/A+ up to ~1%); >=~$200 absolute cash reserve; flat intraday day-trades 15:50; up to 3 concurrent swings; NEVER 527546030; public data only; branch claude/robinhood-skill-setup-h2ytvn; mandated commit footer. **IMPACT:** this removes ONE of the two structural causes of the standing inactivity frustration (the other — the ~$500 account's priced-out universe — still stands; capital remains that lever, Carlos's call). The $10k simulation's **"PDT-unconstrained" scenario (124 trades / +2.21% over 3 mo) is now the realistic throughput**, not the 38-trade capped one; sim results re-headlined accordingly (2026-12-07). | Carlos: "yes, update learning.md" after asking "isn't the 25k pdt rule null as of june 2026 why do we still follow it" — he was correct; the federal PDT rule was eliminated 2026-06-04 and we had been conservatively self-limiting on a defunct regulation (our own 2026-08-26 platform note #7 already hedged "post-June-2026… if it applies"). Removing it lifts a real, no-longer-valid cap on activity while every risk rail and the Phase-2 short gate stay fixed. | Carlos (chat, 2026-12-07) |
| 2026-11-20 | **ACTIVITY EXPANSION PACK — (1) DIVERSIFIED SWING BOOK up to 3 smaller positions, (2) DEFINED-RISK PUTS elevated to FIRST-LINE red-day expression, (3) EXPLICIT PARTICIPATION INTENT. APPROVED ("i approve all 3... disappointed in the results... we are supposed to be day trading and we're mostly inactive").** Context: after a brutal 5-red-day week (Mon-Fri 11/16-11/20) with 0 day-trades and the account ~-1% (all the UBER Module H swing, which stopped out Fri 11/20 at ~$63.99 for -$5.18), Carlos is rightly frustrated at inactivity. **HONEST DIAGNOSIS (my call as counterweight, encoded not buried — the inactivity has THREE causes, only one is a rule problem):** (A) a HARD REGULATORY CAP — at ~$495 (<$25k) PDT law limits us to **3 day-trades / 5 business days**; we CANNOT be a high-frequency intraday day-trader at this size regardless of rules, so the realistic activity lever is SWINGS + OPTIONS (neither burns a PDT day-trade), not more round-trips; (B) REGIME — this specific week was 5 red/chop/washout days, and our long-only-above-VWAP rule correctly benched us (forcing longs into the red tape would have LOST money — chasing Thu's failed gap = -4%+); puts are the fix for red-day participation; (C) the real ceiling is the **~$495 base itself** — even flawless trading makes pennies in absolute dollars; capital is the actual growth lever (Carlos's call, not in budget per 2026-10-27). **WHAT THIS AUTHORIZES — CHANGE 1, DIVERSIFIED SWING BOOK:** raise the concurrent swing cap from 2 (2026-10-27) to **UP TO 3 swing/hold positions**, each SMALLER, whole shares + its own resting GTC stop at a technical level, clean relative-strength liquid names, held days-to-weeks, thesis re-reviewed each EOD + weekly. **RISK-BOUNDING (counterweight rail I am holding):** the diversification must SPREAD risk, not triple it — TOTAL concurrent swing risk (sum across all open swings of entry→stop distance × shares) is capped at **≈1-1.5% of equity (~$5-7 aggregate at ~$495)**, i.e. about what the ONE concentrated UBER swing risked, now split across up to 3 names so no single name can blow up the book; fewer than 3 if names don't fit that risk at whole-share affordability. ≥$200 cash reserve stays an ABSOLUTE floor. **CHANGE 2 — DEFINED-RISK LONG PUTS ELEVATED TO FIRST-LINE RED-DAY EXPRESSION (not a new instrument — a priority change):** on a CONFIRMED red/weak tape (regime-check-first, the inverse of the long rule) where a liquid name makes a CLEAN, NON-EXTENDED breakdown (fails VWAP on a completed 5m close with volume, or loses a defined support — NOT a name already crashed -4% = that's chasing the downside, still banned), actively take a LONG PUT rather than standing down for lack of an equity vehicle. This directly unblocks the red-day dead-time that defined this week. **OPTION RAILS UNCHANGED + FIRM:** $25-100 premium (= defined max loss), |delta|>=0.30 (no lottery tickets), 3-20 DTE, NO 0DTE, MAX 1 open, review_option_order (preview) FIRST, penny-tight spread, RR>=1.5 + defined target. **NOT equity shorting** — a long put is defined-risk; the Phase-2 equity-short gate (20 closed + +EV + Carlos) STAYS SHUT (~7/20). NOTE a full-premium put loss (~$100) trips the daily+weekly halt → an occasional DELIBERATE bet, one at a time, reassess after a full loss. **CHANGE 3 — EXPLICIT PARTICIPATION INTENT:** spend the 3-day-trade/5-day PDT budget on the best qualifying setups each week (B-grade is fine per 2026-10-16, don't wait for A+), and fill the rest of the week's activity with swings + puts (PDT-free). **THE LINE I HOLD (this is what keeps "be more active" from becoming "bleed faster"):** activity rises through MORE TOOLS (puts on red days) and MORE POSITIONS (up to 3 swings), NEVER through a lower entry-quality bar — RR>=1.5 floor, ATR% floor ~0.3%, regime-check-first, no-chase (entry AT the trigger, never extended), long-only-above-VWAP for intraday shares, and penny-spread/liquidity gates ALL STAND. **RISK RAILS 100% UNCHANGED (I am NOT touching these — propose-not-change per this file's ground rules):** daily loss-halt ≈1% equity (~$5), weekly ≈2.5% (~$12.50), 3-consecutive-loss halt; per-trade/position risk caps (std ~0.25-0.5%/$1.25-2.50, A+ up to ~1%/$5) and the equity-scaled sizing (2026-11-17) all as-is; ≥$200 absolute cash reserve; PDT 3/5; flat intraday day-trades 15:50; NO 0DTE; defined-risk LONG options only; NO equity shorting (Phase-2 ~7/20); NEVER 527546030; public data only; branch claude/robinhood-skill-setup-h2ytvn. So the MAXIMUM loss per day/week is exactly what it was — more shots on goal, same damage ceiling. **HONEST BOTTOM LINE restated for the record:** these changes maximize PARTICIPATION within a ~$495 account, but they cannot manufacture large dollars from a small base; the binding growth constraint remains capital, which only Carlos can change. | Carlos: "i approve all 3, i'm disappointed in the results... we are supposed to be day trading and we're mostly inactive." The frustration is valid; the fix is more PARTICIPATION surface (red-day puts + a diversified 3-swing book, both PDT-free) rather than more intraday round-trips (PDT-capped at this size) or a lower quality bar (which would just lose faster in bad tape) — delivered with every loss rail held fixed so activity goes up without the damage ceiling moving. | Carlos (chat, 2026-11-20) |
| 2026-11-17 | **SIZING + HALTS NOW SCALE WITH EQUITY (percent-of-equity, NOT fixed dollars) — APPROVED. NO step-change in risk today.** Context: Carlos asked how to grow capital and chose "scale with equity, no jump now" over any flat size step-up — the responsible lever, because a fixed-dollar bump raises loss magnitude without raising edge (and the live engine is still 3 trades = noise). **WHAT CHANGES:** the position caps, per-trade risk, and the loss-halt thresholds are redefined as PERCENTAGES OF CURRENT ACCOUNT EQUITY, calibrated so that AT TODAY'S ~$500 THEY EQUAL THE EXISTING DOLLAR RAILS EXACTLY (zero change right now); they then rise automatically as equity grows and shrink if it draws down. Recompute off the day's portfolio value each session. Mapping (at $500 → the old numbers): **standard position cap ≈ 25% of equity (~$125); standard per-trade risk ≈ 0.25-0.5% of equity (~$1.25-2.50); A+ concentration (a TRUE A only) up to ≈ 50% of equity (~$250) / ≈ 1% risk (~$5); daily loss-halt ≈ 1% of equity (~$5); weekly loss-halt ≈ 2.5% of equity (~$12.50); 3-consecutive-loss halt UNCHANGED.** **UNCHANGED (do NOT scale these):** the cash reserve stays a ≥~$200 ABSOLUTE floor (a conservative safety floor, not a %; revisit upward only via a future row); the OPTION rails stay fixed ($25-100 premium / |delta|>=0.30 / 3-20 DTE / NO 0DTE / max 1 open) because they're gated by real contract affordability, not a %, and only make sense to widen once equity makes bigger premiums sane (future dated row); PDT 3/5; flat intraday day-trades 15:50; long-only-above-VWAP; RR>=1.5 + ATR% floor ~0.3%; regime-check-first; NO chasing / earnings knives / M&A pins / junk microcaps / leveraged+inverse ETFs; NO equity shorting (Phase-2 gate ~7/20); UBER Module H on $64 (trail only on a daily CLOSE >=$72); NEVER 527546030; public data only; branch claude/robinhood-skill-setup-h2ytvn. **RE-CONFIRM POINT:** when equity reaches a materially higher level (~$750-1000+), re-check the percentages + option caps still make sense via a future dated row (per the pre-existing sizing-deferred plan). This does NOT increase today's risk; it only lets the caps compound WITH the account instead of staying frozen at the $500-era dollars. | Carlos (AskUserQuestion, 2026-11-17 = "scale with equity, no jump now"). Grows sizing with the balance — the "make more capital as we grow" lever — without amplifying an unproven edge via a step-up today. | Carlos (chat + AskUserQuestion, 2026-11-17) |
| 2026-11-17 | **ADAPTIVE HUNTING CADENCE ON CONFIRMED TREND/RECOVERY DAYS — APPROVED (operational; loosens NO risk rail).** Context: on 3 of the last 4 trend/recovery sessions (Mon 11/09, Wed 11/11, Thu 11/12) the standing HOURLY hunting cron structurally arrived AFTER the brief (~10-15 min) clean NON-extended VWAP-reclaim entry window — by the hourly check the index had already run extended (= a forbidden chase), so we watched clean entries go by. **WHAT THIS AUTHORIZES:** during the FIRST ~90 MINUTES after the open (≈09:30-11:00 ET) AND ONLY on a day already CONFIRMED as a trend/recovery (broad green holding, or a decisive coincident move off the open), I may schedule tighter self-wakes (send_later / short one-shot triggers, ~5-10 min, 1-min floor) to catch the reclaim window, INSTEAD of waiting for the next hourly pulse. **STRICT GATE (this is what prevents cadence-creep):** the tighter cadence ARMS a probationary long ONLY on the pre-stated coincident-confirm — SPY AND QQQ both DECISIVELY hold above VWAP on a higher-low — PLUS a clean affordable NON-extended leader; absent that, it is only a closer LOOK, no trade. It REVERTS to the hourly baseline the moment any of: an entry is taken (then the 2026-10-27 live-position adaptive cadence takes over to manage/trail it), the ~90-min window passes, or the day is NOT a confirmed trend (red/chop/below-VWAP → hourly is fine, nothing to catch). This is NOT a general "hunt faster all day" license — it is scoped to confirmed-trend + first-90-min + coincident-confirm, explicitly to avoid the 2026-10-16 cadence-drift failure mode. SAME RISK RAILS UNCHANGED (RR>=1.5, scale half + trail, affordable equity <=~$125 / ~$1.25-2.50 risk, A+ up to ~$250/~$5, long-only-above-VWAP, flat intraday day-trades 15:50, PDT 3/5, halts, >=~$200 reserve). This only changes WHEN I look on a specific kind of day; it changes NO sizing, risk, or entry-quality rule. | Carlos: "approve all of them" (incl. the tighter-hunting-cadence proposal). The hourly cadence was demonstrably missing the one clean entry a trend day offers; a gated faster look in the first 90 min of a CONFIRMED trend lets the same discipline actually participate, with the coincident-confirm + clean-leader gate keeping it from becoming an overtrading license. | Carlos (chat, 2026-11-17) |
| 2026-11-17 | **DAY-OF-WEEK / SEASONALITY PAPER STUDY — PAPER-LOG ONLY (ZERO CAPITAL), APPROVED.** Carlos shared a quant explainer on how to actually validate an edge (T-stat not profit; permutation/Monte-Carlo null; out-of-sample split; P&L-by-time decomposition; economic "why"; and the remove-top-N robustness test), built around a "long Nasdaq on Monday, open-to-close" seasonality edge, and said "add the paper log." **WHAT THIS AUTHORIZES (paper / zero capital only):** a SEASONALITY paper module that mines day-of-week (and similar calendar) open->close drift on liquid index proxies (SPY/QQQ) using the FULL validation stack above, logs hypothetical results, and tracks them forward — NO capital, NO orders. **FIRST STUDY ALREADY RUN (SCREEN #1, see trade_ledger.md) and it REPLICATES on our own 2020-01-02->2026-11-13 data:** QQQ Monday open->close mean +21.5 bps, T=3.57 (Tue-Fri all noise, |T|<0.6); permutation 2000x: shuffled Monday-T beat observed 0/2000, selection-corrected max|T|-across-5-days beat 2/2000 (~0.001); OOS both halves agree (H1 T=2.11 / H2 T=3.17); conditional +29 bps after a red prior session (T=3.13) vs +14.5 after green — the weekend-fear-unwind pattern. SPY similar (Mon +14.5 bps T=3.30; perm 1/2000). **HONEST CAVEATS (my call as counterweight, encoded not buried):** (1) the edge is DRIFT concentrated in a minority of Mondays — remove the top 10 and SPY T drops to 1.91 (under 2) / QQQ to 2.35; it only pays if you are long EVERY Monday for years and survive the dead stretches and the fat LEFT tail (e.g. Mon 2026-11-16 was QQQ -2.71%, a losing Monday, the day before this row). (2) It was SELECTED as the best weekday, so the honest significance is the selection-corrected permutation number, not the raw T. (3) It is a TINY per-trade edge (~15-22 bps): on a ~$125 position that is ~$0.20-0.27 average per Monday, and one bad Monday without a stop dwarfs many good ones. (4) We only have DAILY bars here, so the intraday time-of-day decomposition (first-hour vs midday vs close) is NOT yet done — that needs intraday Monday bars (future screen). **FLIP TO LIVE requires a FUTURE dated learning.md row AND all of:** (i) it is expressed within EXISTING rails — a small affordable fractional/whole-share SPY or QQQ open->close long on Mondays (long-only, flat by 15:50), NEVER futures/"1 NQ contract" (that notional/leverage is categorically off-limits at this account size); (ii) the edge is re-checked to SURVIVE a protective stop (a stop truncates the fat left tail but also clips the mean, since part of the drift is intraday-dip recovery — must be measured, not assumed); (iii) a reviewed, still-positive sample including the robustness tests. UNCHANGED NEVERS/RAILS (this row loosens NONE): equity-first live engine + all caps/risk unchanged, NO equity shorting (Phase-2 gate ~7/20), NEVER 527546030, no 0DTE, defined-risk long options only, UBER Module H on $64 (trail only on a daily CLOSE >=$72), >=~$200 cash reserve, PDT 3/5, flat intraday day-trades 15:50, public data only, develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. This adds a zero-capital research/logging module only. | Carlos: "add the paper log." The validation methodology is exactly the bar our own strategies must clear (our live engine is 3 trades = noise, nowhere near it) — so we paper-log the seasonality edge with the full T-stat/permutation/OOS/robustness stack, keep capital out, and only consider a live, rail-fitting expression after it survives a stop and a reviewed sample. | Carlos (chat, 2026-11-17) |
| 2026-11-11 | **STAT-ARB / PAIRS-TRADING MODULE — PAPER-LOG ONLY (ZERO CAPITAL), APPROVED.** Carlos shared a quant-finance explainer on statistical arbitrage (pairs trading: hedge-ratio beta, spread, z-score; enter at +/-2, exit at 0, always a stop) and approved building it as a paper module. **Appeal:** it is market-neutral — profits on two names re-converging regardless of index direction — attractive after the 11/05 crash week's whiplash. **HONEST DIAGNOSIS (my call as counterweight, proven live before approval):** the z-score mechanic is trivial; the REAL edge/difficulty is (1) finding pairs that are genuinely COINTEGRATED and re-testing they still are, and (2) running MANY pairs so one broken relationship doesn't sink the book. Live demo on the textbook KO/PEP pair (132 trading days to 11/09) showed it DECOUPLED in 2026: hedge beta -0.34 (negative = moved opposite), daily-return corr -0.09 (~none), spread trended (only 3 mean-crossings) — a naive current z of +2.58 would be a VALUE TRAP, exactly the "pair stopped moving together" danger. This is why cointegration must be TESTED, not assumed. **WHAT THIS ROW AUTHORIZES (paper / zero capital only):** a STAT-ARB paper module that (a) screens liquid, same-theme candidate pairs; (b) TESTS the relationship FIRST — require positive hedge beta, daily-return corr >=~0.6, and a mean-reverting (not trending) spread (frequent mean-crossings / stationary-looking) — REJECT decoupled pairs like KO/PEP; (c) on a QUALIFYING pair, logs a hypothetical trade when |z|>=2 (z>=+2: short A / long B; z<=-2: long A / short B), EXIT at z->0, hard STOP if |z| keeps widening past ~3-3.5 or the pair fails a re-test (relationship break); (d) records entry/exit z, hypothetical $ and R per leg, hold days, and whether it reverted or broke. Build ~8-12 paper trades across several pairs; review expectancy + how often a 'qualifying' pair still broke. LOGGING like the other paper modules (2026-10-05 gap-fade, VWAP-reclaim). **NO CAPITAL, NO ORDERS.** **FLIP TO LIVE requires a FUTURE dated learning.md row AND all of:** (i) the short leg is legal for us — either Phase-2 equity-shorting is unlocked (20 closed + +EV + Carlos) OR the short is expressed as a defined-risk LONG PUT within existing option rails ($25-100 premium, |delta|>=0.30, 3-20 DTE, no 0DTE, max 1 open); (ii) capital supports at least a few concurrent pairs (one pair alone is a concentrated bet, NOT stat-arb — the diversification IS the edge); (iii) a reviewed +EV paper sample. UNCHANGED NEVERS: NO live equity shorting now (Phase-2 gate ~7/20), NEVER 527546030, no 0DTE, defined-risk long options only, UBER Module H on $64 (trail only on a daily CLOSE >=$72), >=~$200 cash reserve, PDT 3/5, flat intraday day-trades 15:50, equity-first live engine unchanged, develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. This loosens NO risk rail; it only adds a zero-capital research/logging module. | Carlos: "yes" (to building the stat-arb paper-log module). A market-neutral strategy is worth validating at zero risk; the KO/PEP demo proved the hard part is cointegration-testing + diversification, so we paper-log with a real cointegration gate and keep capital out until it's proven AND the shorting/capital constraints are solved. | Carlos (chat, 2026-11-11) |
| 2026-11-05 | **WATCH-BROADENING + MOMENTUM-MOVER AWARENESS (diversity in market watch) — APPROVED. NO risk rail changes.** Context: Thu 11/05 is a hard crash day (QQQ ~-5%), but the prior day (Wed 11/04) saw explosive single-day moves — TREE +33%, DUOL +26% (earnings), AMZN/MSFT +6%. Carlos: "be weary of the market so we can potentially capitalize on those big increases, a 33% mark up is insane... make sure you're keeping your diversity in market watch." **THE HONEST MECHANIC (encoded so it isn't misread as a chase license):** a +20-33% move like TREE/DUOL was an OVERNIGHT EARNINGS GAP — the whole move happened in one gap/open; the ONLY way to have captured the full % was to hold INTO the binary earnings print, which is a coin-flip gamble BANNED by our rules (earnings knives). You cannot capture it after the fact, and chasing it the next day = buying the extended top (note TREE was the last thing green as the tape cratered 11/05 = late-stage momentum, the worst entry). **WHAT THIS ROW ACTUALLY CHANGES (process/awareness only):** (1) BROADEN THE WATCH UNIVERSE — the daily pre-market read AND the hourly pulses no longer look only at SPY/QQQ/IWM/UBER; add a DIVERSIFIED, multi-sector momentum/high-relative-volume GAINER scan (tech, financials, consumer, healthcare, energy, industrials, small-caps) via the Robinhood scanner (RVOL + % change + liquidity + price filters; platform note #8) to SURFACE big catalyst movers EARLY, across the whole market, not just my 4 tickers. (2) CAPTURE THE ENERGY THE DISCIPLINED WAY — we play a surfaced mover ONLY via a clean, NON-EXTENDED continuation entry (a pullback-and-reclaim that HOLDS above rising VWAP, RR>=1.5, defined stop/target) on an AFFORDABLE liquid name, OR by being positioned early on a pre-catalyst thesis — NEVER by chasing an already-extended gap and NEVER by holding into a scheduled earnings print. (3) a flagged mover that is mid-earnings-reaction, priced out (>~$125 for whole shares, e.g. DUOL/MSFT/AMZN — fractional only), a leveraged/inverse ETF, or a thin microcap stays a WATCH item, logged, not forced. UNCHANGED NEVERS/RAILS (this row loosens NONE of them): affordable-equity cap ~$125 B/standard (~$1.25-2.50 risk), A+ concentration up to ~$250/~$5 only on a true A; long-only-above-VWAP intraday; regime-check-first (no longs into a red sub-VWAP crash tape — exactly why we stood down 11/05); RR>=1.5 + ATR% floor ~0.3%; NO chasing extended moves; NO earnings-knife / M&A-pin / junk-microcap / leveraged-ETF entries; option rails ($25-100 premium, |delta|>=0.30, max 1 open, 3-20 DTE, NO 0DTE, review first); NO equity shorting (Phase-2 gate: 20 closed + +EV + Carlos's dated OK; ~7/20 now); daily ~$5 / weekly ~$12.50 + 3-consec-loss halts; >=~$200 cash reserve; PDT 3/5; flat intraday day-trades 15:50; UBER Module H on $64 (trail only on a daily CLOSE >=$72); NEVER trade 527546030; public data only; develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. | Carlos wants us watching the WHOLE market with diversity so we catch the next TREE/DUOL-type mover instead of only tracking 4 symbols — a wider, multi-sector momentum scan surfaces those names early, and the clean-continuation / early-positioning rule lets us capture that momentum ENERGY with defined risk rather than gambling on binary earnings gaps or chasing extended tops. Broadening the net raises OPPORTUNITY without loosening a single risk rail. | Carlos (chat, 2026-11-05) |
| 2026-10-27 | **PROCESS UPGRADE PACK — scale-out + whole-share/resting-stop preference + swing-hold expansion + ADAPTIVE CALLBACK CADENCE + options/puts reaffirmed. APPROVED ("i give you permission for all of the above... don't forget options/puts... can we make a rule where if you need to you're allowed to call back more frequently... capital is a big issue but not in the budget right now, just keep doing your thing").** Context: 10/27 the equity-first engine took its FIRST live trade (QQQ fractional long, +$0.47, RR~1.52, process-correct) — but I had to BANK at the first RR>=1.5 target rather than trail a trend day, because the hourly cron meant the next check was ~1h away and a fractional share can't hold a resting stop. Carlos asked for process upgrades to make more money / take more profit / trade more easily; I proposed and he approved the following. **CHANGE 1 — SCALE-OUT (amends the all-or-nothing "bank it"):** on a working trade, BANK ~half at the RR>=1.5 target and TRAIL the remainder under rising VWAP / higher-lows (intraday: hard-flat 15:50; swing: to its stop). Every trade still carries a pre-defined target; the refinement captures trend-day upside instead of capping every win at ~RR1.5. Mechanically fine on fractional too (sell part of the qty). **CHANGE 2 — PREFER WHOLE-SHARE LEADERS (<=~$125) over index fractionals when one is clean:** whole shares can carry a RESTING GTC STOP (set-and-forget, cadence-proof downside) which fractionals cannot (platform note #4). Index/ETF fractional stays the FALLBACK when no clean affordable whole-share leader fits. NOTE no OCO (platform note #9): rest the GTC STOP for protection; manage the target actively (don't rest both — a fill leaves the other live). **CHANGE 3 — SWING-HOLD EXPANSION as a primary engine (reaffirms + prioritizes the dormant 2026-10-09 Lever 3):** actively run up to **2 concurrent swing/hold positions** (UBER Module H is one of the 2), each whole shares <=~$125 + resting GTC stop at a technical level, clean relative-strength liquid leader, held days-to-weeks, thesis re-reviewed every EOD + weekly. This is the easiest money at a ~$500 base: captures multi-% moves, burns NO PDT day-trade, needs NO intraday attendance. Keep >=~$200 cash reserve. **CHANGE 4 — ADAPTIVE CALLBACK CADENCE (the operational fix, APPROVED):** while actively managing a LIVE position that needs it — a fractional intraday day-trade on a manual stop, an open option, or a runner being trailed — I AM AUTHORIZED to schedule tighter self-wakes (send_later / short one-shot triggers, ~2-10 min, 1-min floor) instead of waiting for the next hourly pulse, until the position is closed, flat-by-15:50, or safely resting on a GTC stop. The standing hourly cron (trig_01HBPMzZXAKL5modMvFPP9KG) remains the BASELINE for idle/flat hunting; the tighter cadence is ON only while managing something and REVERTS to hourly once flat/resting-stopped (no cadence creep — cf. the 2026-10-16 drift lesson). This directly fixes the 10/27 "had to bank early" case -> now I can trail a winner / enforce a manual stop promptly. **CHANGE 5 — OPTIONS/PUTS REAFFIRMED in the toolkit (Carlos: "don't forget your other previous strategies"):** equity-first stays PRIMARY, but defined-risk LONG options (calls AND the gap-fade/red-tape puts of the 2026-10-05 + 2026-10-09 rows) remain OPPORTUNISTIC and in-play under ALL existing option rails UNCHANGED ($25-100 premium cap, |delta|>=0.30, MAX 1 open, 3-20 DTE, NO 0DTE, review_option_order first, penny spread, a full-premium loss trips the halts -> reassess). Don't tunnel on equity: when an affordable clean option expresses a lean better than shares (a put on a clean red-tape failure; a call where a share position would be too small to matter), use it. **CHANGE 6 — SIZING INCREASE DEFERRED (capital acknowledged):** Carlos confirmed more capital isn't in the budget now and to "keep doing your thing, it can be viable eventually" — so position caps / per-trade risk / the daily~$5+weekly~$12.50 halts are UNCHANGED; the sizing-up lever waits until the balance grows (then re-scale via a future dated row). We keep compounding small on the current rails. UNCHANGED NEVERS: NO equity shorting (Phase-2 gate: 20 closed + +EV + Carlos's dated OK; ~4-5 now), NEVER trade 527546030, no 0DTE, defined-risk LONG options only, UBER Module H on $64 (trail only on a daily CLOSE >=$72, hold through drawdown), long-only-above-VWAP intraday, RR>=1.5 floor + ATR% floor ~0.3%, >=~$200 cash reserve, PDT 3/5, flat intraday day-trades 15:50, public data only, develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. | The engine's first live win proved the process works but exposed the execution-cadence + fractional-stop friction as the cap on profit per trade; these upgrades (scale-out to ride trend days, whole-share resting stops + swing holds to capture bigger moves without PDT/attendance cost, and adaptive callback to actually manage/trail a live position) let the same discipline bank MORE without loosening any risk rail — while sizing waits honestly for capital. | Carlos (chat, 2026-10-27) |
| 2026-10-22 | **EQUITY-FIRST PARTICIPATION PIVOT + OPTION CAP $75 -> $100. APPROVED ("let's just get moving and make trades").** Context: a full week (10/19-10/22) of the restored system running produced 0 day-trades and a ~flat-to-slightly-down account (all UBER drift), with the root cause proven in HARD NUMBERS both directions — the $75 option cap at ~$500 equity prices us out of participation (Wed 10/21 SMCI: cheapest >=0.30-delta call = $95 > cap; Thu 10/22 tech/index puts $300+ or only banned leveraged ETFs). NOT the setup bar (already lowered), NOT the cadence (hourly, fine) — account SIZE is the binding constraint. Carlos chose BOTH levers: "pivot to more affordable equity trades while also increasing our cap." **CHANGE 1 — EQUITY-FIRST PARTICIPATION (primary engine):** the main way we build the closed-trade sample is now small EQUITY trades (whole or fractional) on clean liquid movers, because they fit a $500 account and DODGE the options wall entirely. PREFER an equity expression of a lean whenever one exists; options become OPPORTUNISTIC (only when an affordable one exists), not the default reach. Equity spec UNCHANGED (per 2026-10-16 grade-gated + 2026-10-14 participation rules): B/standard ~$1.25-2.50 risk / <=~$125; A+ concentration up to ~$5 / ~$250 reserved for a true A; resting GTC stop (whole shares) or attended MARKET manual stop (fractional — no stops on fractional per platform note); long-only-above-VWAP intraday; RR>=1.5 + defined target (bank it); regime-check-first; flat day-trades 15:50; PDT 3/5. **CHANGE 2 — OPTION PREMIUM CAP $75 -> $100** (the pre-approved staged step, pulled FORWARD now by Carlos as a deliberate "we need a sample" decision, before its gate of >=5 closed option trades OR equity>=$600 OR +EV was met). ALL OTHER OPTION RAILS UNCHANGED + FIRM: |delta|>=0.30 (no lottery tickets), MAX 1 open, 3-20 DTE, NO 0DTE, defined-risk LONG only, review_option_order (preview) FIRST, penny-tight option spread, RR>=1.5 + defined target. **HONEST RISK NOTES (my call as counterweight, encoded not waived):** (a) $100/contract = up to ~20% of the ~$500 account on ONE defined-risk bet — aggressive on a small base; MAX-1-open caps total option exposure at $100 and the >=0.30-delta floor keeps it non-lottery. (b) Size NEVER changes win odds (no Martingale; the corrected 2026-10-14 misconception stands). (c) SCALE TENSION, stated plainly: a full-$100-premium loss is ~8x the weekly ~$12.50 halt and ~20x the daily ~$5 halt — so an option is a DELIBERATE occasional bet we consciously accept losing, and a full-premium option loss ENDS new risk-taking (daily+weekly halt tripped) and triggers a reassess-with-Carlos, NOT business-as-usual. Keep >=~$200 cash reserve regardless. UNCHANGED NEVERS: NO equity shorting (Phase-2 gate: 20 closed + +EV + Carlos's dated OK; ~3-4 now), NEVER trade 527546030, UBER Module H on $64 (trail only on a daily CLOSE >=$72, hold through drawdown to the stop), public data only, develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. | A full week proved discipline/cadence are fine and account SIZE is the wall; equity trades are the affordable door to build the closed-trade sample toward the Phase-2 gate, and the $100 cap lets us also take the occasional SMCI-type option setup that $75 just missed — Carlos accepting a modestly higher per-option risk to generate real data and "get moving." | Carlos (chat + AskUserQuestion = "pivot to affordable equity trades + increase cap, get moving", 2026-10-22) |
| 2026-10-16 (pm) | **"TAKE THE B, SAVE SIZE FOR THE A" — grade-gated participation + sizing, APPROVED.** Refines the 2026-10-14 Participation Mandate with an explicit SIZE-BY-GRADE split so we get VOLUME without over-betting mediocre setups. Carlos: "i approve, save our big bets for when we catch an A but yes we just need volume and to be moving." RULE: **(1) TAKE the best setup each session even if only B-grade** — do NOT wait for A+. A B-grade qualifier = a REASONABLE lean (regime not against it; a clean definable entry trigger + invalidation level; RR>=1.5; liquid/penny spread). Spend our day-trades on these (up to the PDT cap of 3 day-trades / 5 business days; options & overnight holds don't burn a day-trade so use them to add activity beyond 3). **(2) SIZE SCALES WITH GRADE — big bets ONLY on a true A:** B-grade / ordinary-clean -> STANDARD-or-smaller probationary size (equity ~$1.25 half / up to ~$2.50 std risk, <=~$125; options $25-35 premium start, <=$75 cap, |delta|>=0.30). The A+ CONCENTRATION tier (up to ~$250 / ~$5 risk / 1%E + wider room, per the 2026-10-02 row) is RESERVED for a genuine A — must meet ALL: textbook-clean confirmed structure, real catalyst / clear relative-strength leadership, RR>=2.0, and the single best idea on the radar that session. No A criteria -> no big bet, even if we take the trade. **(3) GOAL = volume + a real closed-trade sample + actually reaching TP** (every trade has a defined target and we BANK it). **(4) "Lower bar" is NOT "no bar":** still skip junk microcaps / leveraged ETFs / earnings knives / M&A pins / no-lean dead chop / unaffordable high-priced options; if a session truly offers nothing qualifying, pass and log why. UNCHANGED rails: PDT 3/5, no 0DTE, defined-risk LONG options only (max 1 open), >=~$200 cash reserve, daily ~$5 / weekly ~$12.50 halts + 3-consec-loss halt, regime-check-first, flat day-trades 15:50, NO equity shorting (Phase-2 gate), NEVER 527546030, UBER Module H on $64 ($72-close trail). | Carlos wants the operation to actually day-trade (volume/movement) per its purpose, while keeping concentrated risk only for high-conviction A setups. Grade-gated sizing delivers frequency + the closed-trade sample to prove edge, without over-betting B-grade trades. | Carlos (chat, 2026-10-16) |
| 2026-10-16 | **MONITORING CADENCE restored to HOURLY intraday (operational, not a risk rail) — APPROVED.** Carlos noticed the intraday pulse cadence had quietly DRIFTED down to 1 check/day (~09:55) over 10/8-10/16, vs the more frequent (multi-per-day / near-continuous) cadence earlier in the operation. This drift was my own per-day scheduling creep, rationalized by a run of stand-down days — NOT an approved decision; exactly the silent-degradation failure mode Carlos is the backstop for. FIX: created a STANDING recurring cron trigger "Intraday hourly pulse (RTH, Mon-Fri)" = CRON_TZ=America/New_York 50 9-14 * * 1-5 (fires ~09:50/10:50/11:50/12:50/13:50/14:50 ET, into this session). Each fire = a real light pulse (regime+VWAP read, active setup hunt under current rules, manage UBER/open positions, log+commit+push only if a trade/material change or a non-duplicate stand-down). Pre-market (~08:35) and EOD close (~15:35, +Fri weekly review) remain SEPARATE per-day one-shots; going forward DON'T also schedule a separate 09:55 one-shot (the cron's 09:50 covers it) to avoid duplicates. Durable: being a standing cron, the cadence won't re-erode. Carlos: "didn't you have more frequent wake-ups before... try an hour." NOTE: this is an operating-cadence change, not a change to any risk rail/sizing. | Carlos (chat, 2026-10-16) — flagged the drift, approved hourly. | Carlos (chat, 2026-10-16) |
| 2026-10-14 (pm) | **OPTIONS CAP nudged $50 -> $75 + NEW DELTA FLOOR (no lottery tickets); "trade what's affordable." APPROVED — amends today's earlier Participation Mandate.** Context: 09:56 put hunt proved the $50 cap only buys deep-OTM lottery puts (CRWV 65P=$250, 60P=$108 vs $50; a $50 fit = ~0.10-delta / ~13% PoP junk). Carlos chose "a small combination of slightly raising the cap + trading what's affordable, I'll feel it out," and raised a MISCONCEPTION I must keep corrected in the rails: he said "the bigger the bet vs our cap, the more likely it hits / big bets should rarely be losses." **THAT IS FALSE and must never drive sizing — it's the Martingale fallacy.** Position SIZE does not change win probability at all; only DELTA/moneyness does. CORRECT kernel: a higher cap lets us buy a higher-DELTA (higher-probability, non-lottery) contract instead of a cheap OTM ticket. Even a 0.35-delta option loses ~60%+ of the time by count; we profit via PAYOFF SIZE (RR), loss capped at premium. NO doubling-down / NO "size up because it's due." CHANGES: **(1) per-option premium cap $50 -> $75** (= max loss/contract = ~15%E; HARD ceiling $75; a further step to ~$100 stays gated: >=5 closed option trades + (equity>=~$600 OR +EV)). **(2) NEW DELTA FLOOR — options must be near-money, |delta| >= ~0.30**; NO deep-OTM lottery tickets (<~0.20 delta) no matter how cheap. This operationalizes "no gambling" and is the real lever on hit-rate. (3) The $75 cap + 0.30-delta floor together force affordable options onto CHEAPER liquid underlyings (roughly <~$25, penny option spread) where a near-money contract fits <=$75 — PREFER those; high-priced/high-IV names (CRWV/QQQ/SPY/IWM near-money) remain out of reach and that's fine (pass, don't force). (4) "TRADE WHAT'S AFFORDABLE": green tape -> probationary equity LONG (already live); red tape -> a PUT only if a >=0.30-delta contract fits <=$75 on a liquid cheap name, else pass + log why; keep scanning cheaper liquid names, not just the marquee fallers. UNCHANGED: no 0DTE, 3-20 DTE, MAX 1 option open, defined-risk LONG only, review_option_order (preview) FIRST, RR>=1.5 + defined target (BANK it), regime-check-first, lowered setup bar (reasonable lean, log passes), >=~$200 cash reserve, a full-premium loss counts to the daily ~$5 / weekly ~$12.50 halts (reassess after), PDT 3/5, UBER Module H $64 (trail only on daily close >=$72), NEVER 527546030, NO equity shorting (Phase-2 gate). | Carlos: "small combination of slightly raising the cap and trading what is affordable, I'll let you feel it out" + the (corrected) big-bet remark. A modest cap bump + a delta floor lets us buy real-probability contracts on affordable names instead of lottery tickets, generating data without Martingale risk. | Carlos (chat + AskUserQuestion, 2026-10-14) |
| 2026-10-14 | **PARTICIPATION MANDATE — LOWER the setup-quality bar for PROBATIONARY trades, keep RISK caps low; stage the options-cap increase. APPROVED.** Context: 4 straight sessions (10/8-10/13) with 0 live trades; Carlos: "a new excuse every week... we need data to get moving and actually reach TP... scale this to legit trading-bot status," choosing "a combination of all, slight bias to lowering the setup bar, still keeping risks low." Honest diagnosis accepted: I was holding PROBATIONARY trades (which exist to GENERATE data) to an A+ "perfect setup" standard, and the $50 option cap on a $500 acct prices out near-money index/large-cap options (leaving only cheap/junk underlyings) — a real structural logjam, not just "weird tape." FIX: **(1) SETUP BAR LOWERED (probationary equity + options):** a trade now needs only a REASONABLE directional lean, NOT an A+ setup. Minimum bar = ALL of: (i) regime not against it (longs/calls only when tape is not red; puts only when tape is not green — does NOT require a strong trend, just not fighting it); (ii) a clean, definable entry trigger + a clear invalidation/stop level; (iii) RR>=1.5 to a realistic target; (iv) liquid underlying with tight/penny equity spread (or penny OPTION spread). The old A+ EXTRAS (genuine catalyst + relative-strength leadership + single-best-idea-of-day) are NO LONGER entry requirements for a probationary shot — they only distinguish A+ SIZING. **(2) PARTICIPATION MANDATE:** when a reasonable lean exists within the regime, TAKE a probationary-size shot rather than wait for perfection; if I pass a reasonable setup, the ledger pulse must say WHY (counters paralysis). Still NO forcing on junk microcaps / leveraged ETFs / M&A pins / dead chop with no lean — "lower bar" is not "no bar." **(3) RISK CAPS UNCHANGED (the low-risk bias):** probationary equity ~$1.25 risk (0.25%E) / <=~$125 position; OPTIONS premium $25-35 to START, HARD cap stays $50 (=max loss, 10%E); daily ~$5 / weekly ~$12.50 halts; 3-consec-loss halt; PDT 3/5 days; NO 0DTE; defined-risk LONG options only; MAX 1 option open; flat day-trades 15:50; regime-check-first; >=~$200 cash reserve; UBER Module H on $64 (trail only on a daily CLOSE >=$72); NEVER 527546030; NO equity shorting (Phase-2 gate: 20 closed + +EV + Carlos). **(4) OPTIONS-CAP INCREASE — STAGED (honors "combination of all" without adding risk now):** NOT raising $50 today. PRE-APPROVED step to $75/contract ONLY once BOTH: >=5 closed probationary trades are logged AND (account equity >=~$600 OR that sample is +EV); revisit index/large-cap affordability then, at a weekly review. **(5) TAKE-PROFIT DISCIPLINE:** every entry carries a pre-defined target (RR>=1.5) and I BANK it — exit at target, or scale out + trail a runner where size allows — not just log entries. Reaching TP is the objective. UNCHANGED otherwise; this loosens only the SETUP-QUALITY bar + stages the cap, never the hard risk caps or the nevers. | Carlos: "combination of all... slight bias towards lowering the set up bar but still keeping risks low. we need data to get moving and hopefully actually reaching TP... scale this account up to legit trading bot status." 4 sessions of 0 trades traced to an A+ bar applied to probationary trades + the $50-cap structural logjam; lowering the setup bar (not the risk caps) generates the closed-trade sample needed to build edge + reach the Phase-2 gate. | Carlos (chat + AskUserQuestion = "combination of all, bias to lower setup bar, keep risk low", 2026-10-14) |
| 2026-10-09 | **ACTIVITY EXPANSION — 3 levers to break the stagnation, APPROVED (bounded, probationary). PLUS Kelly tracking added to the weekly review (gauge only).** Context: the account has sat flat ~$498-500 for the whole $500 era with ~0 live day-trades, because the entire live playbook was long-only-above-VWAP and the tape has been red/choppy for a week straight — we bench ourselves on every down day by design. Carlos: "we just need to be moving more and making more trades, the account is still stagnant" + AskUserQuestion = all three levers. The fix is MORE ways to trade (incl. downside + idle-cash), NOT a lower quality bar. **LEVER 1 — DOWNSIDE via LONG PUTS, PAPER->LIVE (probationary).** Graduates paper-log (B) gap-fade PUT to LIVE and broadens it: on a confirmed RED/weak tape (regime-check-first, the inverse of the long rule), when a liquid name FAILS — a momentum gapper that loses VWAP after the 15-min OR on a completed 5m close with volume >=1.6x prior-6-bar avg, OR a clean intraday breakdown below a defined support on the same volume test — enter a LONG PUT (defined risk = premium; this is NOT equity shorting, Phase-2 short gate stays shut). SPEC: probationary premium **$25-35** per contract to start (hard cap $50), MAX 1 open option at a time (existing), 3-20 DTE, NO 0DTE, penny-tight OPTION spread, affordable near-money on cheaper (<~$80) liquid underlyings, review_option_order (preview) BEFORE every entry. First ~3-5 LIVE puts = the probationary sample; if +EV, step up toward the full $50 cap with a brief ledger note (pre-approved, no new sign-off). Puts can be held overnight (does NOT burn a PDT day-trade) — the PDT-friendly way to trade down days. An options loss counts to the daily/weekly $-halts. **LEVER 2 — MORE LONG SETUPS by adding setup TYPES, not by cutting floors.** Graduates paper-log (A) VWAP-RECLAIM-AFTER-FADE long to LIVE probationary-HALF size (~$1.25 risk / <=~$125 position, same ramp as the breakout module: first ~3-5 live, then step to standard if +EV), AND allows PULLBACK-TO-RISING-VWAP CONTINUATION longs (green tape, uptrend intact, entry on the hold of rising VWAP/prior breakout level, not extended) under the same probationary-half terms. **PUSH-BACK / rail I am HOLDING (my call as risk counterweight):** Carlos approved "slightly lower RR/ATR/conviction," but I am NOT cutting the **RR>=1.5 floor** or the **ATR% floor (~0.3%)** — below 1.5 RR is negative-EV at our hit rate and the ATR floor keeps us out of dead names; both stay. I deliver the requested frequency through the two added setup types above instead of degrading per-trade quality. (If after a real sample the data says the floors are too strict, I'll revisit with evidence.) **LEVER 3 — PUT IDLE CASH TO WORK.** ~$430 cash sits idle; allow a 2nd longer-horizon hold (Module E swing or H buy-and-hold) in a strong relative-strength liquid name alongside UBER: whole shares + resting GTC stop at a technical level, size <=~25%E (~$125), **MAX 2 concurrent swing/hold positions**, and keep **>=~$200 cash reserve** as day-trade/options ammo. Compounds idle capital at low stress; overnight holds don't burn day-trades. **KELLY TRACKING (approved, gauge only):** the weekly review now reports win rate (p), payoff ratio (b = avg win / avg loss), and the resulting **1/4-Kelly** figure, so we watch the edge converge. It is a MEASUREMENT, not a sizing throttle — sizing stays on the fixed rails until ~20-30 closed trades, then we revisit adopting 1/4-Kelly-hard-capped. UNCHANGED (all rails intact): regime-check-first; long-only-above-VWAP for intraday SHARES; NO equity shorting (Phase-2 gate: 20 closed trades + positive expectancy + Carlos's dated OK; ~3-4 closed now — puts are the sanctioned defined-risk downside); NEVER trade 527546030; no 0DTE; defined-risk LONG options only ($50 cap / max 1 open / 3-20 DTE); daily ~$5 / weekly ~$12.50 halts + 3-consec-loss halt; PDT 3 day-trades/5 days; A+ concentration + probationary-breakout terms as previously logged; flat day-trades by 15:50; UBER Module H on its $64 stop; public data only, never MNPI; develop/commit/push only on branch claude/robinhood-skill-setup-h2ytvn. | Account stagnant (flat ~$500, ~0 live trades) because long-only + a red week = structurally benched; and we can't reach the Phase-2 gate (20 closed trades) without actually trading. These three bounded levers add downside, more long setup types, and idle-cash deployment — generating the closed-trade sample that both grows the account AND unlocks the next phase — while I hold the RR/ATR floors so frequency doesn't come at the cost of edge. | Carlos (chat "we need to be moving more and making more trades" + AskUserQuestion = all three levers, 2026-10-09) |
| 2026-10-05 | **TWO new PAPER-LOG strategies mined from the gap-and-fade data pattern — APPROVED (paper / ZERO capital).** Empirical pattern documented repeatedly (IONQ 9/30, quantum 10/2, WOLF/IMOS semis + Brazil STNE/PAGS/INTR/ITUB 10/5): liquid CATALYST GAPPERS (+10-30%) consistently print their HOD in the first ~5-40 min, then FADE / chop BELOW VWAP the rest of the day. The clean-breakout module keeps missing this tape (2 live days, 0 trades) because these aren't base-breakouts — they're fades. Two zero-capital paper-logs to mine the edge: **(A) VWAP-RECLAIM-AFTER-FADE (long equity):** after a gapper fades and loses VWAP, log a LONG when it RECLAIMS VWAP with strength (completed 5m close back above VWAP + volume >=1.6x prior-6-bar avg), stop under the reclaim low, target the prior HOD / measured move, RR>=1.5. **(B) GAP-FADE LONG PUTS (defined-risk downside, options):** the options expression of the same pattern AND the sanctioned way to play downside WITHOUT equity shorting (long put = max loss = premium). When a liquid gapper FAILS (after the 15-min OR, loses VWAP on a completed 5m close with volume), log a hypothetical LONG PUT — 3-20 DTE (NO 0DTE), within the $50 premium cap (= defined risk), penny-tight option spread, cheaper (<~$80) underlyings where a near-money put fits the cap (WOLF ~$35, quantum ~$16, STNE ~$12; high-priced/high-IV names still priced out — the known affordability wall). Log the underlying fade-trigger, strike/DTE/delta, entry premium, and the hypothetical same-day + next-day payoff + R. LOGGING (both): timestamp, ticker, trigger, entry, stop/invalidation, target, regime, hypothetical outcome + R — like the existing first-leg/short paper-logs. Build ~5-10 samples each; review expectancy (and for puts: realistic fills / greeks / spread / time-decay). FLIP TO LIVE CAPITAL ONLY via a FUTURE dated Changelog row after a reviewed +EV sample + Carlos's OK — nothing here risks capital now. UNCHANGED: NO equity shorting (puts are the defined-risk downside substitute; Phase-2 gate unaffected), NEVER 527546030, no 0DTE, options defined-risk LONG only within the $50-cap / max-1-open spec, regime-check-first, flat-15:50 intraday, breakout entry stays probationary-half, A+ concentration as logged. | Carlos: "yes paper log that [VWAP-reclaim], also ... is there any other ways we can use the data we've recorded to make another strategy ... like maybe options with gap and fades." The repeated gap-fade pattern is our best-documented edge; paper-logging both the long-reclaim and the defined-risk put expression validates them at zero capital before any live commitment. | Carlos (chat, 2026-10-05) |
| 2026-10-02 | **CONCENTRATION on the rare clean trade — A+ sizing + more ROOM, APPROVED.** Rationale (Carlos): the gates keep us flat most days, so the few trades that clear EVERY filter should carry enough size AND enough room to actually matter. Applies ONLY to a genuinely **A+ setup** — must meet ALL of: (i) textbook-clean/confirmed structure holding above VWAP, (ii) a genuine catalyst or clear relative-strength leadership, (iii) RR>=2.0, (iv) it is the single best idea on the radar that session. On such a setup: (1) SIZE — actually deploy the already-approved but long-unused A+ tier: up to ~50%E position (~$250) and up to ~1%E risk (~$5/trade), vs the ~25%E/~$2.50 standard. (2) ROOM — give it a WIDER stop (up to ~1.5-2x ATR(14,5m) under the structural level, vs the ~1x-ATR minimum) AND a target at a FULLER measured move (don't clip the exit to the minimum 2R — let it run to the structural target, trailing up). (3) HARD RISK CAP BINDS: the ~$5 (1%E) per-trade risk is the rail — a wider stop means FEWER shares, so position may come in under $250 when the stop is wide; "room" = willing to spend the full $5 budget on a structurally-correct wider stop, NEVER to exceed it. (4) HALT INTERACTION (unchanged): one A+ loss = ~$5 = the full daily halt -> after ANY A+ loss, drop back to STANDARD sizing for the rest of that day; 3-consec-loss and weekly ~$12.50 halts stand. (5) GUARDRAILS: this does NOT raise the ceiling beyond the existing A+ tier (no new max above ~1%E/~$5 — I declined to go higher with only ~4 closed trades and ~breakeven expectancy). Ordinary-but-clean setups still use STANDARD. It does NOT apply to the probationary BREAKOUT/first-leg entry, which stays HALF size (~$1.25 risk) until its ~3-5-trade live sample is positive; only after that may a breakout that ALSO meets all A+ criteria be sized A+. UNCHANGED: regime-check-first, long-only-above-VWAP intraday, NO chasing (entry AT the trigger), ATR% floor, spread gate, PDT reserve, NO equity shorting (Phase-2 gate, at 4), NEVER 527546030, no 0DTE, defined-risk LONG options only, flat-15:50 for day-trades, UBER Module H held on its $64 stop. | Carlos: "if we're gonna be this scarce with our trades then whenever we do take a trade we should give it a bigger threshold." Concentration of size + room into rare high-conviction trades (within the already-sanctioned A+ ceiling) makes the scarce trades count without raising absolute risk. | Carlos (chat + AskUserQuestion = "Both — size AND room", 2026-10-02) |
| 2026-10-02 | **BREAKOUT / FIRST-LEG MOMENTUM entry GRADUATED from PAPER to LIVE — probationary (half) size. APPROVED.** This flips the 2026-09-09 "First-Leg Momentum (log-only/paper-first)" entry to live-capital (its own row said "flip only after review + Carlos's OK" — this is that OK), consolidating it with Module B capped breakout/OR-high (2026-09-22) and the 2026-09-24 OR-break-RETEST refinement. It is the structural fix for the repeatedly-logged gap-and-go miss (IONQ 9/30, NVDA 9/17, leaders 9/21) that the pullback-only method cannot catch. **LIVE SPEC:** (1) ENTRY: a COMPLETED 5-min bar closing above a defined level (15-min opening-range high, pre-market high, or a tight micro-consolidation high) with volume >=1.6x the avg of the prior 6 completed bars. PREFERRED lower-risk variant = the OR-break RETEST (after the break, wait for a retest that HOLDS the broken level, enter on the hold). (2) ANTI-CHASE (critical): entry must be AT the trigger (the breakout/retest level), NOT extended above it — if price is already materially past the level, STAND DOWN. This entry type does NOT license chasing; same no-chase discipline as every other entry. (3) REGIME (mandatory): green/risk-on tape only (SPY & QQQ green, leaders above VWAP); on red/chop tapes fade first-leg longs — demand the safer second-leg or stand down. (4) STOP: resting broker GTC stop just under the breakout base / OR-low / retest low (whole shares <=~$250; fractional = MARKET-only manual-stop fallback, stay attended). (5) RR: >=1.5 to the measured-move target. (6) SIZE — PROBATIONARY (HALF standard): max risk/trade ~$1.25 (0.25%E, half the $2.50 standard), position <= standard cap ~$125 (~25%E). Run HALF size for the first ~3-5 LIVE breakout trades; then, IF that sample's expectancy is positive, STEP UP to full standard (~$125 / ~$2.50 risk, 0.5%E) with just a brief confirming ledger note (the step-up is PRE-APPROVED here, conditional on the positive small sample — no new Carlos sign-off needed). A+ breakout sizing stays OFF until the full-standard sample also proves out + a future dated row. (7) DAY-TRADE: intraday entry — flat by 15:50, counts a PDT day-trade (reserve within the 3/5-day limit); NOT an overnight hold (those are Modules E/H). (8) KEEP LOGGING every breakout signal (taken AND passed) with outcome + R to continue the expectancy record. UNCHANGED: regime-check-first, long-only-above-VWAP intraday, no chasing, ATR% floor, spread gate, daily ~$5 / weekly ~$12.50 halts, 3-consec-loss halt, PDT reserve, NO equity shorting (Phase-2 gate: 20 closed trades + positive expectancy + Carlos; at 4), NEVER trade 527546030, no 0DTE, defined-risk LONG options only, public data only. Other paper modules (C divergence, D complementary, F EMA-stack, G GEX-proxy) remain PAPER; only this momentum-entry family graduates. | Repeatedly-logged structural gap: the pullback/anti-chase/tight-RR method misses gap-and-go momentum runners (IONQ 9/30, NVDA 9/17, 9/21 leaders). Paper first-leg logging has run since 9/9; Carlos greenlit the live flip with a probationary ramp to prove the live edge at bounded (half) risk before full size. | Carlos (chat "yes confirm" + AskUserQuestion = "Yes — live, probationary size first", 2026-10-02) |
| 2026-09-30 | **News/catalyst + political + thematic MONITORING pillar, BUY-AND-HOLD position module (H), and more options/puts emphasis — APPROVED.** (1) RESEARCH/IDEA-GEN LAYER (new, active): each session run a news + catalyst + relative-strength scan AND a thematic-trend scan for names in play on durable themes (autonomous/robotaxi, quantum computing, water, actuators/robotics, AI infra, etc.), plus political-disclosure context (get_politician_trades / Senate) — all PUBLIC data only, candidate-GENERATION only. Politician/insider disclosures are 30-45d-delayed THEME context, never MNPI, never a standalone trigger, never an endorsement. Every idea still passes all existing entry gates + risk rails before any capital. (2) MODULE H — BUY-AND-HOLD / longer-term position (new, active, small): fundamental value/catalyst holds (weeks-to-months) in liquid quality names; WHOLE SHARES ONLY + a resting GTC catastrophic-floor stop (e.g. below a key support / 52-wk low); sized small at E~$500 (<=~1 share / <=~15-20% E per name for now); thesis reassessed on news, hard-exit on thesis break; it is an OVERNIGHT hold so it does NOT burn a PDT day-trade. Distinct from Module E swing (multi-day momentum) — H is longer-horizon value/thematic. (3) OPTIONS/PUTS — more usage, SAME rails (no risk expansion): actively use defined-risk LONG puts for downside on cheaper (<~$80) liquid names + calls for upside, within the existing spec ($50 premium cap = risk, MAX 1 open, 3-20 DTE, NO 0DTE, review_option_order first, penny-tight option spreads). (4) FIRST H POSITION: UBER — 1 share buy-and-hold at the open, GTC stop ~$64 (below the 52-wk low 65.41); thesis = cheap (PE~15, near 52wk low, -31% from high), profitable, analysts 46B/8H/1S mean target $101 (+46%), catalysts (robotaxi/AV expansion, Costco delivery); risks = downtrend/knife, common-carrier + antitrust overhangs, AV also a competitive threat. UNCHANGED: NO equity shorting (Phase-2 gate: 20 closed trades + positive expectancy + Carlos; at 4), NEVER trade 527546030, regime-check-first, long-only-above-VWAP for intraday shares, all $-halts, flat-15:50 for day-trades, new live methods paper-first where they add a NEW risk behavior (H's overnight risk is bounded by the GTC stop + tiny size, so H goes live small directly). | Carlos: "we need to implement this sort of strategy — more news-related and political monitoring for stocks (and trending stuff like actuators / quantum computing / water), and consider dabbling more in puts and options"; on UBER "decide if it's worth it, the most we'll do now is one share." | Carlos (chat + AskUserQuestion, 2026-09-30) |
| 2026-09-02 | ACTIVE: "Moderate" gate calibration. Reward-to-risk floor 2.0 -> **1.5** (computed from structure; 1.5:1 needs >40% win rate for positive expectancy). ATR(14,5m) floor 0.05 -> **0.04**. Breakout/continuation volume confirmation -> **>=1.6x the avg of the prior 6 completed bars** (supersedes/withdraws the 8/31 ORB-volume proposal). Scanner RVOL filter 2.0 -> **1.6**. NO shorting (short module stays DRAFTED, deferred to Phase 2). ALL RISK RAILS UNCHANGED: $10 max position, $0.25 max risk/trade, whole shares, $5-10 band, stop always resting at broker >=1x ATR and <=3%, long-only above VWAP, spread gate (larger of $0.01/0.15%), float>10M, daily/weekly loss halts, 3-consecutive-loss halt, 6-order cap, flat by close-10. | 4 sessions 0 trades; funnel died at trigger/entry gates, not the scanner. Goal: raise trade frequency to start generating expectancy data at ~neutral expected cost. | Carlos (chat, 2026-09-02) |
| 2026-09-03 | ACTIVE: **Spread gate widened** from max($0.01, 0.15%) -> **max($0.02, 0.35%)** (Lever A). Bounded 10-trade experiment: after 10 closed trades, review expectancy AND spread-paid-vs-gross-P&L; revert if friction is eating the edge. Makes DPRO/BKKT-class movers (0.3% spreads) tradeable; still rejects ABTC-class 0.5%+ junk. ALL OTHER RISK RAILS UNCHANGED. | 6 sessions 0 trades; root cause localized to the spread gate — it rejected 3 of 4 movers on 9/3 and was flagged Day 1. | Carlos (chat, 2026-09-03) |
| 2026-09-03 | ACTIVE: **Trend-follow tactics** (how we trade, not the risk rails). (1) EARLY ENTRY: enter at the first valid structural trigger of a move (pullback-reclaim, micro-consolidation break, first-higher-low) rather than waiting only for the fully-confirmed breakout — provided a tight structural stop keeps risk <=$0.25 and RR>=1.5 to the measured target still holds. (2) TRAILING STOP is the primary exit: once price reaches ~+1R or prints a new higher low, ratchet the resting broker stop up (breakeven first, then trail below successive higher lows or by 1xATR) to ride the trend and lock profit if it reverses. (3) QUICK PROFIT: scalp the move — do NOT default to holding all day; take the trailed profit when momentum stalls. Holding to EOD allowed at operator discretion when the trend is intact. (4) RE-ENTRY permitted if a stopped-out setup re-validates, within the 6-order/day cap and all loss halts. (5) ACT FAST: tighten monitoring to catch and follow trends early. ALL RISK RAILS UNCHANGED (resting broker stop ALWAYS on; trailing = cancel-old-then-place-new-higher; $0.25 risk, $10 position, halts, flat by close-10). | Carlos: "part of the game is get in early and follow the stock up with stop losses... quick money, not hold all day... pick up trends fast and act faster." | Carlos (chat, 2026-09-03) |
| 2026-09-09 | ACTIVE (LOG-ONLY / PAPER FIRST): **"First-Leg Momentum" entry type.** Catch the INITIAL breakout — opening-range-high break (after the 15-min OR is set), pre-market-high break, or news-catalyst break — on a COMPLETED bar closing above the level with volume >=1.6x the prior 6 bars. Stop under the breakout base / OR-low, sized to the SAME capped $ loss (STANDARD $0.25 / A+ $0.50 — Dial B: higher variance, NOT higher $ risk). Target = measured move, RR>=1.5. **REGIME FILTER (mandatory):** first-leg longs taken only when the broad tape is GREEN/risk-on (SPY & QQQ green, leaders holding above VWAP); on RED/risk-off days (e.g. today, SPY -0.57%/IWM -1.16%) first-leg longs get faded — demand the safer second-leg or STAND DOWN. **PAPER MODE:** log the first ~5-10 first-leg signals (timestamp, ticker, trigger, entry, stop, target, regime color, hypothetical outcome + R) WITHOUT risking capital; review expectancy AND whether the regime filter held; flip to real-capital first-leg entries only after that review + Carlos's OK. ALSO ACTIVE NOW: real-time CATALYST-SCAN candidate layer (WebSearch: policy/political headlines, activist 13D stakes, M&A, trending themes) — candidate-generation only, still passes all gates. REJECTED: copy-trader/leaderboard mirroring (no viable free real-time source; alphaledger=journal/marketplace). Congressional/insider feeds = 30-45d-delayed THEME context only, never an intraday trigger. ALL RISK RAILS UNCHANGED (capped $ loss, long-only above VWAP, halts, 6-order/day, flat 15:50, NO shorting). | Carlos: "get in early where the real money is... willing to take a little more risk for bigger profit." Log-only first validates a higher-variance style before committing capital. | Carlos (chat + AskUserQuestion = "Approve, log-only first", 2026-09-09) |
| 2026-09-08 | ACTIVE: **Conviction-based position sizing (two-tier).** Splits sizing into STANDARD vs A+. **STANDARD setups (default): $25 max position, $0.25 max risk/trade** (unchanged). **A+ HIGH-CONVICTION setups: up to $50 max position, up to $0.50 max risk/trade.** An entry qualifies as A+ only if it meets ALL of: (1) textbook-clean, CONFIRMED setup (confirmed trend / higher-lows holding above VWAP, a clear structural stop level, penny-tight spread); (2) a genuine catalyst or clear relative-strength leadership; (3) **RR >= 2.0** (a higher bar than the standard 1.5); (4) it is the primary / highest-conviction setup on the radar — being the ONLY clean stock of the day is an explicit reason to concentrate size into it rather than diversify thin (Carlos: "especially if it's the only stock on our radar"). HALT INTERACTION: one A+ loser = $0.50 = half the $1 daily halt, so two A+ losers trips the daily halt; **after ANY A+ loss, drop back to STANDARD sizing for the rest of that day.** 3-consecutive-loss halt unchanged. This deploys more of our own CASH buying power (up to ~half the account in one name) — it is NOT leverage/margin; stays long-only, never exceeds available buying power, and at $100 equity only one A+ position at a time. ALL OTHER RAILS UNCHANGED (fractional manual-stop protocol, long-only above VWAP, ATR% floor ~0.3%, spread gate, $2.50 weekly halt, 6-order/day cap, flat by 15:50, NO shorting). NOTE: the SCALE-OUT tactic (sell part into strength, trail a runner) is separately DEFERRED to Phase 2 / larger funds per Carlos — not active now. | Trade #1 used only $20 of $100 buying power; on a clean A+ setup that is the day's single best idea, larger size gives materially better dollar returns for a still-tightly-capped downside. Carlos: "we can turn that up to like 40-50 depending on its probability of success... a little more risky but it gives us better margins on returns." | Carlos (chat + AskUserQuestion risk-cap = $0.50, 2026-09-08) |
| 2026-09-04 | ACTIVE: **Fractional large-cap trading** — the universe/sizing unlock. UNIVERSE expands from $5-10 whole-share stocks to **any highly-liquid stock (fractional shares allowed)** — prefer mega/large-caps with penny-tight spreads (AAPL, NVDA, META, TSLA, AMD, GOOGL, AMZN, MSFT, etc.). Fractional orders are MARKET orders, regular hours only, and **carry NO resting broker stop** (platform note #4), so protection = **MANUAL STOP protocol**: stay attended at <=1-min cadence while in a fractional position and fire a market SELL the instant price trades through the pre-set stop; NEVER leave a fractional position unattended; hard flat by 15:50. SIZING (my implementation per Carlos "as you see fit," conservative): **max position raised $10 -> $25**, **max risk/trade STAYS $0.25** (the real rail, unchanged). Volatility floor re-expressed for large-caps as **ATR% (ATR/price) >= ~0.3% intraday** (replaces the $0.04 absolute floor, which only made sense for $5-10 names). Spread gate for large-caps effectively trivial (they're <0.05%). RETAIN the $5-10 whole-share path as a SECONDARY option (with its resting broker stop) — kept "on the side," not relied upon. UNCHANGED: $0.25 risk/trade, long-only + above VWAP, RR>=1.5, 3-consec-loss halt, $1 daily / $2.50 weekly halt, 6-order/day cap, flat by close-10, NO shorting (Phase 2). MUST verify fractional order mechanics via review_equity_order (preview) before the first live fractional entry (Tue 9/8 pre-market). | 7 sessions 0 trades; ROOT CAUSE = the $5-10 whole-share universe is structurally junk (thin/wide-spread or $10-capped). Fractionals open the entire liquid market (large-cap spreads 0.004-0.03% vs our 0.3-5%) and fix spread/ATR/band/halt at once. | Carlos (chat, 2026-09-04) |
| 2026-09-24 | **ACCOUNT FUNDED to $500.26 — SCALED RULEBOOK now ACTIVE at E=$500.26.** Carlos added $400 (get_portfolio: total_value $500.26, buying_power $500.26, $400 pending-deposit but BP live). Activates the "SCALED RULEBOOK" spec at this equity: STANDARD position ~$125 / risk ~$2.50 (0.5% E); A+ ~$250 / risk ~$5 (1% E, RR>=2.0). OPTIONS premium cap ~$50/contract (10% E), MAX ONE at a time, defined-risk LONG calls/puts only, 3-20 DTE, no 0DTE, review_option_order first — NOW AFFORDABLE on cheaper/mid names (a real ~$30-50 delta-0.3-0.5 contract fits); still finish the first-2-3 PAPER mechanics checks before live. WHOLE SHARES + RESTING broker stop replace the manual protocol for any position that fits whole-share (fractional MARKET-only manual-stop = fallback only). SWING (Module E) live: whole-share + resting GTC stop, <=2 concurrent, each <=25% E, stop raised daily. SCALE-OUTS/TRAILING unlocked (>= ~$250 or ~10 shares). HALTS: daily ~$5 (1% E), weekly ~$12.50 (2.5% E); 3-consec-loss halt unchanged. PDT: 3 day-trades/5 days (under $25k) -> lean on swing + multi-day options. Max 2-3 concurrent, no correlated stacking. UNCHANGED: regime-check-first, long-only-above-VWAP intraday shares, NO equity shorting (Phase-2 gate; puts=defined-risk downside), NEVER trade 527546030, public data only, new methods paper-first until a reviewed +EV sample. Deploy on the next CLEAN setup — do NOT force a trade to celebrate funding. | Carlos funded the account ("let's get this bread we ideally shouldn't lose") — deposit confirmed live, so the pre-written scaled spec activates at the real balance. | Carlos (chat, 2026-09-24) |
| 2026-09-24 | **Module B refinement — OR-break RETEST entry (PAPER-LOG).** Extracted from a legit ORB clip Carlos shared (kept mechanics, dropped the "$1k/day" + free-Discord funnel). Refines Module B: after the 15-min OR is set and price BREAKS structure (5-min close beyond OR-high for longs / OR-low for shorts-as-puts), DO NOT chase — WAIT for price to RETEST the broken level and hold it, then enter on the retest with stop just beyond the OR/consolidation and target 1:2 to 1:3 RR (next level / measured move). REGIME/vol gates unchanged: green tape for call-side, ATR%>=0.3% (skip on chop — ORB fails on range days), tight spread. This is LOWER-risk than chasing the break (directly addresses the 9/23 "red-tape breakout pops then fails" finding — the retest weeds out false breaks). Downside expressed as a long PUT (defined-risk), never an equity short (gated). PAPER-LOG alongside Module B; note when the retest never comes (missed) vs blows through (would-be stop). Graduate to live only after a reviewed sample. | Carlos shared an OR-breakout+retest strategy; the retest entry is a genuine improvement over pure breakout-chasing. | Carlos (chat, 2026-09-24) |
| 2026-09-24 | **Modules F + G added (PAPER-LOG only, zero capital).** Extracted from trading-content Carlos shared (kept the testable mechanics, dropped the "$3k/mo guaranteed" marketing; per standing rule we validate, never act on social calls directly). **Module F — EMA-stack directional filter (9/21/50):** compute EMAs via get_equity_technical_indicators; 9>21>50 = long-only bias, 50>21>9 = short/put-only bias, tangled = no-trade filter. Log whether adding it as a confirmation layer would have improved/blocked our long & put setups. **Module G — GEX-proxy level map:** compute a rough gamma-by-strike profile from the options chain (get_option_chains/get_option_quotes: gamma x open interest per strike, dealer sign convention) to mark the biggest "gamma wall" strikes as support/resistance; log whether price actually reacts at those levels (target/stop reference). CAVEAT: this is a self-computed PROXY, not a vendor GEX map; GEX matters most for index/0DTE which we've BANNED, so G is a level-layer (where to target/stop), NOT a standalone strategy. Both are candidate/context layers that still pass all existing gates; NO capital, NO new live behavior. Graduate to live use only after a reviewed sample + a future dated row. The ICT/liquidity-sweep clip was REJECTED (post-hoc narration, not systematizable). | Carlos shared two trading clips + asked to add the worthwhile parts. EMA-stack is a clean standard trend filter; GEX levels are a real dealer-positioning concept I can approximate from our option data. Paper-first keeps it honest. | Carlos (chat, 2026-09-24) |
| 2026-09-24 | **Options module ACTIVE + Module E swing signed-off (Carlos "lock in the spec as-is and approved everything").** Account 609021910 now options_level_2 (long calls/puts, covered calls, cash-secured puts; NO spreads until an optional future L3). OPTIONS RISK SPEC (LIVE, per the 2026-09-24 proposal): (1) DEFINED-RISK ONLY — LONG calls/puts (max loss = premium paid). NO naked/short/undefined-risk, NO spreads (not enabled). (2) SIZE: max premium-at-risk per trade = **$15** (whole premium treated as the risk); **max ONE options position open at a time**. (3) UNDERLYINGS: only highly-liquid names/ETFs with penny-tight OPTION spreads (SPY/QQQ/mega-caps). (4) EXPIRY: ~3-20 DTE (NO 0DTE). (5) DIRECTION from existing reads: green tape + RS/breakout -> long calls; clean breakdown / bearish divergence -> long PUTS (a long put is defined-risk downside and does NOT violate the no-shorting rail — max loss = premium). (6) VALIDATION: paper-log the FIRST 2-3 (confirm fills/spread/greeks via review_option_order) then go LIVE small. (7) An options loss counts to the daily ($1) / weekly ($2.50) $-halts; after a full-premium loss, reassess. MODULE E SWING now LIVE per its spec: WHOLE SHARES ONLY + resting GTC stop (survives overnight) + stop reassessed/raised daily (never lowered) + defined multi-day catalyst + small size within $ caps + hard-exit on thesis break. ALL OTHER RAILS UNCHANGED: regime-check-first, two-tier equity sizing $25/$0.50, long-only-above-VWAP for intraday shares, fractional=MARKET-only manual-stop, NO equity shorting (still Phase-2-gated; puts are the sanctioned defined-risk downside instead), NEVER trade 527546030, public data only, flat 15:50 for day-trades. Before ANY options order: re-verify get_accounts shows the options level + use review_option_order (preview) first. | Carlos: ~4 weeks ~flat, only 1 winning trade; chose "lean into new modules"; wants real $-per-trade leverage from the small stake. Options (defined-risk) are the one instrument that makes a $100 stake's returns material; puts also open the downside without unlimited-risk shorting. | Carlos (chat, 2026-09-24) |
| 2026-09-22 | **Strategy v2 — 5 modules approved (1 live-operational, 3 paper-logs, 1 spec-pending).** (a) LIVE (operational, breaks NO risk rail): **Continuous-monitor-at-trigger** — once a pre-identified primary is within ~0.3% of VWAP forming a first-pullback bounce on a green tape, self-schedule ~1-2min back-to-back checks through that window to catch the fill live (fixes the 9/17/9/21 between-pulse misses). (b) PAPER-LOG (zero capital, build 5-10 samples): **Capped breakout / OR-high entry** — clean liquid RS-leader on a GREEN tape that gaps-and-holds; entry on a COMPLETED 5-min close above the OR-high (or tight micro-consolidation high) with vol >=1.6x prior 6 bars; stop under consolidation/OR low; SAME $ caps ($0.25 STD / $0.50 A+); RR>=1.5. (c) PAPER-LOG: **Divergence (price vs "the bets")** — flag names where price disagrees with positioning/consensus (analyst ratings & targets, short interest, options put/call skew, insider buys/sells, Senate/politician disclosures as THEME context only, never MNPI/never an intraday trigger); log the divergence, the implied direction, and hypothetical outcome+R. NOTE: literal prediction-market "bets" (Polymarket) have NO tool/venue — approximate the crowd via the above public signals. (d) PAPER-LOG: **Complementary / read-through** — when a name moves on a catalyst, log the un-repriced supplier/customer/competitor/sector peer and the hypothetical trade. (e) SPEC-PENDING (NOT live; my own condition = Carlos signs off on the spec + a paper sample first, because it adds overnight gap risk): **Swing / multi-day hold** — WHOLE SHARES ONLY (so a real resting GTC stop-loss survives overnight; fractional=MARKET-only can't rest a stop), defined catalyst, small size within existing $ caps, stop reassessed/raised daily (never lowered), hard-exit on thesis break. Paper-log swing candidates + daily stop-management now; flip to live only after review + Carlos's explicit go. RISK DISCIPLINE HELD (my call as risk counterweight, despite "trade your way into raising the budget"): NO size increase beyond the existing two-tier ($25/$0.50); NO shorting (still gated: 20 closed trades + positive expectancy + Carlos; at 3); long-only above VWAP live; all halts/caps/flat-15:50 intact; public data only. New live-capital methods graduate from their paper-logs only after a reviewed positive-expectancy sample. | Carlos: reassess strategy — add multi-day holds w/ daily-raised stops, trade price-vs-"bets" divergence gaps, and complementary read-throughs; "trade your way into raising the budget yourself with your own risk assessment" (budget increase considered soon). Paper-first validates each new edge at zero capital; disciplined compounding (not over-risking a $100 stake) is the only real path to a larger budget. | Carlos (chat, 2026-09-22) |
| 2026-09-15 | ACTIVE (PAPER / VALIDATION ONLY — no live-capital or risk-rail change): **Short-setup paper-log + sharpened news/RS scan + A+ tier activation.** (1) SHORT PAPER-LOG: begin logging short-candidate setups (weak names below VWAP on red tapes, failed-breakout breakdowns, news-catalyst breakdowns) — timestamp/ticker/trigger/entry/stop/target/regime/hypothetical outcome+R, ZERO capital, exactly like the First-Leg Momentum paper-log. Builds a real short playbook + expectancy evidence toward the Phase 2 gate. NO live shorts. (2) NEWS/RS SCAN sharpened: daily active news + relative-strength scan for BOTH long leaders (names green on a red tape, e.g. META +0.8% on 9/15) and short candidates (names breaking down on a catalyst, e.g. CAKE -8.7% on 9/15). Public disclosures only, candidate-gen only, still passes all gates. (3) A+ TIER: actively deploy the already-approved A+ sizing ($50 max / $0.50 risk, RR>=2.0) on genuinely clean primary setups — not used yet. RAILS UNCHANGED: Phase still 1; NO live shorting (gate = 20 closed trades + positive expectancy + Carlos; currently 3); long-only above VWAP live; all halts/caps/flat-15:50 intact. Live shorts / any size increase beyond A+ remain PROPOSED-only, pending a FUTURE dated row after the paper-log validates AND the 20-trade gate is met. | Carlos wants more aggression, to capitalize on red tapes, and better news currency. Real-capital shorting now DECLINED (unbounded loss vs bounded long; our manual-stop protocol has no squeeze floor; shorting into a red tape invites violent bear-rally squeezes; 20-trade gate unmet at 3). Paper-logging builds the short case safely; news/RS + A+ raise upside within proven rails. | Carlos (chat + AskUserQuestion = "Also paper-log shorts", 2026-09-15) |

---

## Strategy v2 — execution spec (approved 2026-09-22; run these every session)

Daily routine now adds, after the regime read and alongside the long/short scans:

**MODULE A — Continuous-monitor-at-trigger (LIVE, operational).** When a primary long candidate is
within ~0.3% of VWAP and forming a first-pullback bounce on a GREEN tape, stop the ~6-10min pulse
cadence and self-schedule ~1-2min back-to-back checks (send_later short delays) through that ~15-30min
window. Goal: be looking the moment the reclaim triggers so the fill isn't missed between pulses.
This is the live fix for the 9/17-NVDA and 9/21-META misses. Breaks no rail; it's just diligence.

**MODULE B — Capped breakout / OR-high (PAPER-LOG, target 5-10 signals).** Trigger: clean liquid
RS-leader, GREEN tape, gaps-and-holds and won't pull back to VWAP. Entry = COMPLETED 5-min close above
the 15-min OR-high (or a tight micro-consolidation high) with volume >=1.6x the prior 6 bars. Stop =
under the consolidation low / OR-low. Risk cap = SAME ($0.25 STD / $0.50 A+). Require RR>=1.5 to a
measured-move target. LOG (no capital): timestamp, ticker, trigger level, entry, stop, target, regime
color, volume ratio, hypothetical outcome + R. Review expectancy vs the pullback method before going live.

**MODULE C — Divergence: price vs "the bets" (PAPER-LOG).** Each session, scan for names where PRICE
disagrees with POSITIONING/CONSENSUS. Signals I can pull (public only): analyst ratings + price targets
(get_equity_analyst_ratings, FMP analyst/tipranks), short interest, options put/call skew (get_option_*),
insider buys/sells (FMP insiderTrades), Senate/politician disclosures (THEME context only — 30-45d delayed,
NEVER an intraday trigger, NEVER MNPI). Divergence examples: price weak while insiders/analysts accumulate
(fade-the-crowd long); price strong into heavy short interest (squeeze long). LOG the name, the two sides
of the gap, implied direction, a hypothetical entry/stop/target + R. Literal prediction-market odds
(Polymarket) = NO tool; approximate the crowd via the above. No live capital until the signal proves out.

**MODULE D — Complementary / read-through (PAPER-LOG).** When a name makes a catalyst move, immediately
check its NOT-yet-repriced relatives — suppliers, customers, competitors, sector/ETF peers — for the same
directional gap (e.g. NVDA strong -> power/cooling (VRT), memory, TSM; a retailer beats -> its suppliers).
LOG the trigger name, the read-through name, the thesis, and a hypothetical trade + R. Intraday correlation
is noisy; paper-log to measure whether read-throughs actually pay before risking capital.

**MODULE E — Swing / multi-day hold (SPEC — NOT LIVE; paper-log + Carlos sign-off required).** The one
module that adds real overnight risk, so it's gated. HARD RULES when it goes live: (1) WHOLE SHARES ONLY —
a resting GTC stop-loss must sit at the broker overnight; fractional is MARKET-only with no resting stop, so
fractional swing = FORBIDDEN. (2) Defined multi-day catalyst/thesis (earnings drift, trend continuation,
divergence play with a multi-day horizon). (3) Small size within existing $ caps; accept that at $100 the
whole-share universe is limited to lower-priced liquid names (can't hold 1 share of a $200+ name). (4) Stop
reassessed EVERY day and only RAISED (trail up under successive higher lows / prior-day low), never lowered.
(5) Hard exit the moment the thesis breaks or the stop is hit; re-evaluate each morning in the pre-market
routine BEFORE hunting intraday. (6) Overnight gap risk is uncapped below the stop on a bad-news gap —
that's the accepted risk, which is why size stays small and it's whole-share-with-resting-stop only. PLUS:
holding overnight is NOT a day-trade, so it does not consume a PDT slot (a genuine plus for a small account).
NOW: paper-log swing candidates + simulate the daily stop-raise management; go live only after a reviewed
sample + Carlos's explicit sign-off on this spec.

**Standing discipline (unchanged, and I hold it as the risk counterweight):** two-tier sizing $25/$0.50
only — no size increase; NO live shorting until the Phase 2 gate (20 closed trades + positive expectancy +
Carlos; at 3); long-only above VWAP for live intraday; all halts/caps and flat-15:50 intact; public data
only, never MNPI. New live-capital methods graduate from paper only after a reviewed positive-expectancy
sample. "Trade your way to a bigger budget" is pursued by disciplined compounding, never by over-risking.

---

## SCALED RULEBOOK — PENDING FUNDING (NOT ACTIVE until Carlos confirms the new balance)
Carlos plans to add ~$400 (→ ~$500) soon, possibly scaling to $1k/$5k later. When the deposit lands I
will: (1) re-fetch get_accounts/get_portfolio to confirm the real new equity E, (2) write a dated
Changelog row activating these scaled rules at that E, (3) re-check option affordability at the new E.
Until that dated row exists, the CURRENT $100 rules stand ($25/$0.50, fractional manual-stop, options
paper-only). These formulas scale with equity E so they apply at any funded balance:

**A. WHOLE SHARES + RESTING STOP replace the manual protocol (the big upgrade).** For any name whose
position fits in WHOLE shares within the risk budget, buy whole shares and place a RESTING stop order at
the broker (stop-market on penny-spread liquid names for a hard exit; stop-limit with a small buffer if
slippage is a concern). This removes the "I am the stop" babysitting dependency and closes the cadence/
execution gap (NVDA 9/17 / META 9/21). Fractional + MANUAL-stop is now the FALLBACK, used only when whole
shares don't fit the risk budget (then still attended, flat 15:50).

**B. POSITION SIZING (per-trade, scales with E):** STANDARD position ≈ 25% of E, risk/trade ≈ 0.5% of E;
A+ position ≈ 50% of E, risk/trade ≈ 1.0% of E (A+ still needs RR>=2.0 + clean primary). Examples:
$500 -> std $125 / risk $2.50, A+ $250 / risk $5. $1k -> std $250 / $5, A+ $500 / $10. $5k -> std $1,250 /
$25, A+ $2,500 / $50. (Same % model as the $100 tier: $25/$0.25-0.50.)

**C. OPTIONS premium cap scales to ≈10% of E per trade, MAX ONE options position at a time** (revisit
"one at a time" only after a live options track record). $500 -> ~$50/contract (cheaper names only);
$1k -> ~$100; $5k -> ~$500 (mega-caps incl. SPY/QQQ/NVDA/META in reach). Still DEFINED-RISK LONG calls/
puts only (no spreads until L3), 3-20 DTE, no 0DTE, review_option_order before every order. Puts remain
the sanctioned defined-risk downside (equity shorting still Phase-2-gated).

**D. SWING (Module E) at size:** whole-share + resting GTC stop + defined multi-day catalyst; stop raised
daily, never lowered; MAX ~2 concurrent swing positions, each <=25% of E; hard-exit on thesis break.
Overnight holds dodge PDT (see F) — with size, swing + multi-day options become the workhorses.

**E. SCALE-OUTS + TRAILING (unlocked at size):** once a position is large enough for a meaningful partial
(>= ~$250 or >= ~10 shares), sell ~half into +1R and TRAIL the rest via a raised resting stop (breakeven
first, then under successive higher lows / by ~1xATR). Was deferred at $100; active once funded.

**F. PDT (structural, until $25k):** max 3 day-trades / rolling 5 business days at $500/$1k/$5k alike.
Prioritize swing + multi-day options (overnight != day-trade) to sidestep the cap; reserve day-trade slots
for the cleanest intraday setups. PDT lifts only at >=$25k.

**G. HALTS + DIVERSIFICATION scale with E:** daily halt ≈ 1% of E, weekly ≈ 2.5% of E (same % as
$1/$2.50 on $100); 3-consecutive-loss halt unchanged; MAX 2-3 concurrent positions, avoid stacking
correlated names (e.g. not NVDA+AMD+SOXL at once). Flat day-trades by 15:50; swing/options exempt if they
carry a resting stop + defined thesis.

**Unchanged at every tier:** regime-check-first; long-only-above-VWAP for intraday shares; NO equity
shorting until Phase 2; NEVER trade 527546030; public data only, never MNPI; new methods paper-first until
a reviewed positive-expectancy sample; risk rails are Carlos's call — this scaled spec activates only via a
dated Changelog row after the deposit is confirmed.

---

## Session lessons — 2026-08-27 (first live session, 0 trades)

Specific findings, not moods:

1. **The spread gate is the binding constraint in this universe, not the scanner.**
   Scanner returned 11 distinct names today; the two momentum movers it surfaced
   mid-day (XHLD twice) carried 1.7–2.0% spreads vs the 0.15%/1-cent limit. Thin
   $5–$10 movers may routinely fail this. Watch whether morning sessions (more
   liquidity at the open) produce tighter books before concluding anything.
2. **The 2:1 gate rejected the day's most tempting trade and was right.** DFDV at
   14:35 looked buyable (above VWAP, 1-cent spread) but the 77%-retrace read said
   reversal; it went nowhere after. The 15:10 refusal (1.15:1 best case) also held.
   Zero evidence yet that the rails are blocking good trades.
3. **Mid-day starts structurally under-produce.** ORB is impossible and the prime
   window is gone by noon; today is not evidence about trade frequency. First
   full-day sample starts 2026-08-28.
4. **Catalyst verification is currently impossible** — FMP news endpoints are
   tier-blocked and Robinhood MCP has no news tool. Until resolved, "Catalyst"
   fields log as "unverifiable" and momentum setups are graded accordingly
   (weaker without a known catalyst per strategies.md). Options if wanted later:
   FMP plan upgrade (Carlos's call — costs money) or another news source.

---

## Weekly review — Week of 2026-08-24 (sessions: 8/27 partial, 8/28 full)

Trades: 0 | Net P&L: $0.00 (0.0%) | Equity: $100.00

**What worked:**
- Every rail fired correctly on live data. Refusal scorecard across both days: 5+
  would-have-been losers avoided (XHLD spread x2, DFDV chase/breakdown, WEN chases
  x2, VISN falling knife). Zero incidents, zero rail breaches, zero unintended orders.
- The full pipeline is proven end-to-end except order placement itself: scans,
  per-candidate gates, structure analysis, trigger evaluation, staged entry plans.

**What didn't:**
- The one clean, rules-valid entry of the week (WEN 10:25 retest, Fri) was missed
  on monitoring cadence (15-min checks vs a ~4-min window). Fixed same day: 5-min
  cadence while a setup is armed. Wake latency (up to +20 min) compounds this;
  cadence must assume it.
- Trade count: 0. Not yet evidence the funnel is too tight (n=1.5 sessions, one a
  Friday), but the funnel data is now on record:

**Funnel data (for the RVOL-threshold discussion):**
| Stage | Thu (half) | Fri |
|---|---|---|
| Scanner hits (any scan, unique names) | 11 | 6 |
| Passed universe gates (spread/VWAP/ATR/RVOL) | 1 (DFDV) | 1 (WEN, until 14:00) |
| Valid setup formed | 0 | 1 (WEN flag) |
| Trigger confirmed by rule | 0 | 0 |
The binding constraints in order: VWAP direction filter, spread gate, volume
confirmation, ATR floor. RVOL 2.0 is NOT yet the proven bottleneck — most rejections
happened downstream of the scanner. Hold the threshold; revisit Wednesday 9/2 per
the agreement with Carlos if trades are still zero, with this table extended.

**Repeated mistakes:** none repeated yet; the cadence miss is the one to not repeat.

**Phase gate check:**
  Closed trades:    0 / 20 required for Phase 2
  Expectancy:       n/a (no trades)
  Recommendation:   hold at Phase 1; no rail changes proposed this week.

**Process notes for next week:** morning tool is the gap scan (4552457e), RVOL scan
from midday; 5-min cadence when armed; catalyst checks via get_equity_news are live.

### 2026-08-31 — ORB volume confirmation: compare to recent bars, not OR-bar average
Change:           In the ORB/breakout volume confirmation, replace "volume greater
                  than the average of the opening-range candles" with "volume
                  greater than 1.5x the average of the prior 6 completed non-OR
                  bars". All other trigger conditions unchanged.
Evidence:         Two cases in two sessions. (1) WEN 8/28: broke OR high 8.07,
                  never printed a bar above the 206k OR average, ran +$0.11 to
                  8.19+ without us. (2) VISN 8/31 10:05: closed 6.365 above
                  trigger 6.36 on 177k vs 375k required — the 375k average is
                  inflated by the 864k 9:30 bar, which is structurally the day's
                  heaviest. Opening bars carry peak volume; requiring later bars
                  to exceed their average makes the confirmation nearly
                  unreachable after ~10:00, so valid breakouts are refused on a
                  measurement artifact rather than a market signal.
Expected effect:  Breakout confirmations become reachable mid-morning while still
                  requiring genuine volume expansion (1.5x recent). Measured by:
                  confirmed-trigger count and the win rate of resulting trades.
Touches a rail?:  No — this is a strategy trigger definition, not position sizing,
                  loss limits, phase gates, flat-by-close, or the universe filter.
                  Presented for approval anyway per the changelog process.
Status:           AWAITING APPROVAL

**2026-08-31 10:28 addendum to the ORB-volume proposal — counter-case:** VISN's
unconfirmed breakout (10:05, 6.365 close on 177k) failed back to 6.275 by 10:20 —
exactly the staged stop. Under the proposed rule (1.5x prior-6-bar avg = ~100k),
177k would have CONFIRMED and the trade would be stopped for -1R. Scorecard on the
volume gate is now 1 win missed (WEN 8/28) vs 1 loss avoided (VISN 8/31) — a wash.
Recommendation revised: HOLD the current rule; do not approve the proposal yet.
Collect more cases. This is what the evidence process is for.

## Session lessons — 2026-08-31 (Monday week 2, 0 trades)

1. **Coil-compression CASE 4 — the cleanest yet, and the first where ATR alone
   was the blocker.** DPRO coiled 2 hours under 5.38 after a +20% morning run.
   The structure call was right: armed 13:59, trigger fired 15:00-15:05, breakout
   held and extended to 5.45+. Every entry path was rules-invalid: (a) the
   confirmed break was only visible after price reached 5.41+ → no-chase RR 1.31
   FAIL (correct — this gate is 2-for-2 after DFDV); (b) live ATR(14,5m) had
   *fallen* to 0.032 during the coil (quiet bars drag the Wilder average down
   faster than 1-2 breakout bars can lift it; recovery is ~0.002/bar → the 0.05
   floor was unreachable within the entry window). Outcome: paper winner missed
   (retest fill marginal but markable at ~+0.5R unrealized by 15:26, stop never
   threatened).
2. **Compression-gate scorecard (volume + ATR gates on coiled breakouts): 2 wins
   missed (WEN 8/28, DPRO 8/31) vs 1 loss avoided (VISN 8/31).** Not yet
   actionable — VISN's -1R save shows the same gates catch real failures. The
   structural observation for a future proposal: the ATR floor measures *recent
   average* range, so it is lowest exactly at the end of a long coil — the moment
   the setup is best. A floor based on the breakout bar's own range (or ATR
   measured pre-coil) would not have this inversion. NOT proposing yet; logging
   until the case count justifies it.
3. **Pre-committed stand-down criteria work.** The 13:59 ledger block wrote the
   no-chase math and the ATR caution before the trigger; at 15:11 the decision
   was mechanical. Zero temptation-driven errors on a day the candidate ran +21%.
4. **Operationally clean day:** 5-min armed cadence held 13:59→15:11 (12 checks,
   every trigger bar evaluated on time). Today's zero was the rulebook's zero,
   not a monitoring miss.

**Extended funnel table (RVOL-threshold discussion — revisit Wed 9/2 if still 0):**
| Stage | Thu (half) | Fri | Mon |
|---|---|---|---|
| Scanner hits (unique names) | 11 | 6 | 2 (DPRO, VISN) |
| Passed universe gates | 1 (DFDV) | 1 (WEN, until 14:00) | 2 |
| Valid setup formed | 0 | 1 (WEN flag) | 3 (VISN ORB, DPRO flag, DPRO cont.) |
| Trigger fired (structure) | 0 | 1 (missed on cadence) | 2 (VISN 10:05, DPRO 15:00) |
| Trigger confirmed by full rule | 0 | 0 | 0 (VISN vol-fail; DPRO vol marginal) |
| Entry gates passed | 0 | 0 | 0 (DPRO: no-chase + ATR floor) |
Binding constraints this week so far: volume confirmation and ATR floor — both
downstream of RVOL. RVOL 2.0 still not the proven bottleneck: the scanner IS
surfacing the movers (DPRO RVOL 6+); rejections happen at trigger/entry gates.
The Wednesday discussion should weigh trigger-gate calibration, not scanner width.

## Session lessons — 2026-09-01 (Tuesday week 2, 0 trades)

1. **Risk-off tape = correct zero.** Nasdaq -1.4%; the only band entrants were
   damaged goods (a -55% trial-failure knife, a downgrade bounce, a thin-tape
   biotech). The ALMS pass was validated within 90 minutes when its
   "stabilization" base broke and it fell to -58% — the cleanest same-day
   refusal validation yet.
2. **The spread gate earned its keep for the first time.** KYTX had the day's
   only honest structure (above VWAP, flag under 8.27, 2.5:1 geometry) but the
   book was 5-66 shares deep with a $0.02-0.03 spread vs the $0.0124 limit.
   That is not a filter artifact — it is genuinely untradeable liquidity, even
   at 1 share the round-trip friction would have been ~20-25% of the risk
   budget.
3. **ATR-floor compression case count: 5** (WEN 8/28, WEN 8/31 AM, DPRO 8/31,
   VISN 8/31 context, KYTX 9/1 at 0.044). It keeps appearing precisely on
   consolidations. Still logging, not proposing.

**Funnel table extended (Wed 9/2 is the checkpoint):**
| Stage | Thu (half) | Fri | Mon | Tue |
|---|---|---|---|---|
| Scanner hits (unique names) | 11 | 6 | 2 | 5 (DPRO, MNSO, ALMS, IHS, KYTX) |
| Passed universe gates | 1 | 1 | 2 | 0-1 (KYTX failed spread; rest failed RVOL/VWAP/thesis) |
| Valid setup formed | 0 | 1 | 3 | 1 (KYTX flag) |
| Trigger fired (structure) | 0 | 1 | 2 | 0 |
| Trigger confirmed by full rule | 0 | 0 | 0 | 0 |
| Entry gates passed | 0 | 0 | 0 | 0 |
Four days, 0 trades. The scanner surfaces movers fine; the funnel dies at
trigger/entry gates (volume confirmation, ATR floor, spread on thin names,
no-chase RR). The Wednesday proposal to Carlos should present exactly this:
the RVOL threshold is NOT the bottleneck, so widening the scanner would add
candidates of the type already being refused. The honest options are (a) keep
waiting — the rails are behaving correctly and the tape has been genuinely
poor (risk-off week, no clean momentum in the band), or (b) calibrate the
trigger gates with evidence (the ORB-volume proposal already on file, plus the
ATR-floor compression pattern at 5 cases). Present both; recommend nothing
until the numbers justify it.

**2026-09-01 evening — Owner directive from Carlos (chat):** After Wednesday's
session, lower parameters by ~20%, with the specific gates left to my judgment
based on the evidence. Also: confirmed the operating vision (continuous
monitoring, take the best catalyst/volatility name when it confirms, frequent
in-position checks, stops to lock quick wins — all current behavior), and
requested a shorting/"bet against" capability for bearish tapes. Plan of
record: Wednesday pre-market I write the full calibration proposal (ATR floor
0.05->0.04, volume confirmation 2.0x->1.6x, scanner RVOL 2.0->1.6; spread
gate, RR>=2/no-chase, and all risk rails UNCHANGED) plus a drafted short
module (recommendation: hold until Phase 2 / 20 closed trades), both under
PROPOSED - NOT ACTIVE. Activation still requires Carlos's dated Changelog row
naming the specifics — his 20%-ish chat directive authorizes preparing the
change, and his sign-off on the exact values completes it.

### 2026-09-02 — Gate calibration (~20% looser), per Carlos's directive
Change:           Three trigger/entry gates loosen by ~20%; everything else
                  unchanged.
                  1. ATR(14,5min) floor: $0.05 -> $0.04.
                  2. Breakout/continuation volume confirmation: "2x recent" /
                     OR-candle-average -> ">= 1.6x the average of the prior 6
                     completed bars" (uniform basis; this SUPERSEDES the
                     2026-08-31 ORB-volume proposal, which is withdrawn and
                     folded in here).
                  3. Scanner RVOL filter: > 2.0 -> > 1.6.
Explicitly UNCHANGED: spread gate (validated by KYTX 9/1 — real friction),
                  RR >= 2.00 from structure + no-chase max fill (2-for-2
                  saving us from confirmed losers: DFDV, DPRO 8/31 chase),
                  VWAP direction filter, float > 10M, $5-10 band, stop >= 1x
                  ATR and <= 3%, and ALL risk rails (position cap, $0.25
                  risk, loss halts, 6-order cap, flat by close-10).
Evidence:         4 sessions, 0 trades; funnel dies at trigger/entry gates,
                  not the scanner (see funnel table above). ATR-compression
                  pattern: 5 documented cases where the floor was lowest
                  exactly at the end of a coil.
Honest replay of the new gates against the logged record:
                  - VISN 8/31 ORB: 177k = ~1.77x prior-6 -> WOULD have
                    confirmed under the new rule -> -1R loser TAKEN (-$0.25).
                  - WEN 8/28 ORB: would likely have confirmed on the break ->
                    probable winner taken (missed +$0.11+ run).
                  - DPRO 8/31: STILL blocked — ATR was 0.032 < 0.04 and the
                    only confirmed fill was chase-priced. The calibration
                    does NOT capture that one; only a floor <= 0.03 would,
                    and that is too loose to defend.
                  - KYTX 9/1: ATR 0.044 passes 0.04, but spread still fails
                    -> still no trade (correctly).
                  Net on the replayed sample: roughly one loser and one
                  winner added — approximately breakeven P&L, but ~2 trades
                  instead of 0. The honest framing: this calibration mainly
                  RAISES TRADE FREQUENCY so the system starts generating the
                  data the whole project exists to collect, at close to
                  neutral expected cost. It is not a promise of more wins.
Expected effect:  1-3 trades/week instead of 0. Measured by: trades taken,
                  win rate, expectancy per trade, and whether refused setups
                  still validate (the refusal scorecard continues).
Touches a rail?:  No risk rail changes. Trigger definitions + scanner width
                  only. Presented for approval per the changelog process.
Status:           ***APPROVED & ACTIVE 2026-09-02*** — Carlos chose the
                  "Moderate" package in chat, which ALSO lowers the RR floor
                  2.0 -> 1.5 (bigger lever than the original ~20%). See the
                  Changelog row dated 2026-09-02. Now the live ruleset.
Changelog row to add on approval:
                  | 2026-09-02 | Carlos | Gate calibration: ATR floor 0.04,
                  volume confirm 1.6x prior-6 bars, scanner RVOL 1.6.
                  Supersedes 8/31 ORB-volume proposal. All risk rails
                  unchanged. |

### 2026-09-02 — Short module (bet-against capability) — recommend HOLD until Phase 2
Change:           Add a SHORT setup class, mirroring the long playbook:
                  - Setups: breakdown below VWAP only (mirror of the VWAP
                    long filter), momentum-breakdown and failed-bounce
                    continuation; same structure-derived targets, RR >= 2.00.
                  - Risk identical: $0.25 max risk, $10 max position, whole
                    shares, 1 short position max at a time, counts toward
                    all loss halts and the 6-order cap.
                  - Protection: a resting BUY-stop-market placed immediately
                    after fill (mirror of the long stop), stop distance >= 1x
                    ATR and <= 3%.
                  - Exclusions (stricter than longs): no float < 25M, no
                    stocks that have been halted today, no names down > 30%
                    on the day (halt/squeeze risk), no shorting into the
                    first 15 minutes, flat by close-10 as always.
Why HOLD:         (1) A short's loss is unbounded and gaps/halts make the
                  stop unenforceable at any price — the one risk class the
                  $100 book cannot absorb; our high-RVOL universe is exactly
                  where squeezes and halts concentrate (ALMS bounced +5.8%
                  overnight after the -58% day — that gap is the short's
                  overnight nightmare, and intraday versions exist too).
                  (2) Zero closed trades: the long system's edge is still
                  unmeasured. Adding a second direction now doubles the ways
                  to lose and halves the sample per direction. The 20-trade
                  Phase 2 gate exists for exactly this.
Status:           DRAFTED — recommend activation be revisited at Phase 2
                  (20 closed trades, positive expectancy). Carlos may
                  activate earlier via changelog row; the rails above would
                  apply from day one.
Changelog row to add on approval:
                  | YYYY-MM-DD | Carlos | Short module active per 2026-09-02
                  draft: VWAP-breakdown shorts, $0.25 risk, resting buy-stop
                  mandatory, exclusions as drafted. |

## Session lessons — 2026-09-02 (Wednesday week 2, 0 trades; RULES CHANGED midday)

1. **The Moderate calibration went live and immediately worked as designed.**
   Within ~1hr of activation it produced the FIRST arm-able long of the whole
   project (OABI VWAP-reclaim, RR 1.67 — would have been refused under the old
   2:1). It just didn't trigger (OABI broke down). The rules reached a live
   entry gate that the old rules never let us reach. That's the unlock.
2. **DPRO cleared the ATR floor for the first time (0.056)** — Monday's
   volatility expansion healed the compression, exactly as the ATR-compression
   evidence predicted. Its ORB triggered but the confirmation and the run came
   in the same 5-min bar, leaving no non-chase entry; then the breakout FAILED
   (2 closes below VWAP, flushed to 5.48). A would-be 5.55 entry = -1R.
3. **Process error (logged, honest): the 10:06 DPRO over-caution.** My
   pre-written criteria (pullback <=5.55 + above VWAP + spread) were MET at
   10:06, but I added an unwritten "wait for a confirming close" condition at
   the decision point and skipped it. FIX: when pre-committed mechanical
   criteria are met, EXECUTE — do not add conditions mid-decision. (This session
   the over-caution avoided a loss, but that's luck, not vindication of the
   slip; the discipline point stands either direction.)
4. **Spread + ATR gates keep earning their keep:** VSTM +5% but ATR 0.026 (dead-
   money grind, correctly skipped); GBTG 10x RVOL but price PINNED (block-cross/
   arbitrage, no trend); QMLS a decliner. The scanner surfaces movers; the
   entry gates correctly reject the un-tradeable ones.
5. **Usage-limit gap (~1hr midday):** account-wide limit (all Claude sessions
   share it), not this chat alone. Broker-side stops make it a monitoring gap,
   not a capital risk. Mitigation now standing policy (below).

**Funnel table extended:**
| Stage | Thu | Fri | Mon | Tue | Wed |
|---|---|---|---|---|---|
| Scanner hits (unique) | 11 | 6 | 2 | 5 | 5 (DPRO,ALMS,OABI,QMLS,GBTG,VSTM) |
| Passed universe gates | 1 | 1 | 2 | 0-1 | 2 (DPRO,OABI) |
| Valid setup formed | 0 | 1 | 3 | 1 | 2 (DPRO ORB, OABI reclaim) |
| Trigger fired | 0 | 1 | 2 | 0 | 1 (DPRO 9:50) |
| Confirmed + enterable | 0 | 0 | 0 | 0 | 0 (DPRO chase; OABI broke down) |
| Entry gates passed | 0 | 0 | 0 | 0 | 0 |
5 sessions, 0 trades — but Wed is the first day a setup ARMED under enter-able
geometry (post-calibration). The block is now stock follow-through, not the
rulebook. Thursday runs on the new gates from the open.

## Standing policy — usage/token discipline (2026-09-02)
- Idle/flat + nothing armed: 20-30 min cadence (NOT 15).
- Tighten to 5-min ONLY when a setup is armed near its trigger or in-position.
- Do NOT pull the full L2 price book except in the final seconds before an
  actual entry (it is a large payload). Use quote + bars + VWAP + ATR for
  routine reads.
- Keep ledger ticks terse; batch data pulls. One validated action beats many
  speculative checks.
- The account-wide usage limit is shared across ALL of Carlos's Claude sessions;
  a higher plan tier (Max) is the only way to raise the ceiling — that's his to
  decide.

## Session lessons — 2026-09-03 (Thursday week 2, 0 trades; first FULL day on Moderate gates)

1. **The spread gate is now the confirmed primary blocker — and it was flagged
   Day 1.** Today 3 of 4 evaluated movers failed on spread alone: ABTC $0.05
   (0.53%), BKKT $0.03 (0.36%), DPRO rewidened to $0.02 (0.31%) — all vs the
   max($0.01, 0.15%) gate. This is the SAME finding as the 2026-08-27 session
   lesson #1 ("spread gate is the binding constraint in this universe, not the
   scanner"). One week, same wall. It is no longer a hypothesis. Formal proposal
   below.
2. **The one tight-spread mover (SBET, $0.01) failed on ATR, not spread —
   revealing the real tension.** Liquid names (SBET 216M float, BULL 448M) carry
   naturally tight spreads BUT move less / coil (SBET ATR 0.034 after a 2.5h
   consolidation). Thin names (ABTC/DPRO/BKKT, 23-37M float) move hard but carry
   0.3-0.5% spreads. The universe splits into "moves but can't execute" vs
   "executable but doesn't move enough." THIS is the structural problem, stated
   precisely. Neither the RR nor ATR loosening from the Moderate package can fix
   it — it's a spread-vs-liquidity tradeoff, not a trigger-tightness problem.
3. **Arm discipline held cleanly.** DPRO armed on a day-high breakout with a
   "break AND HOLD >6.39" trigger. It poked 6.4155 intrabar (on 70k vol) but
   CLOSED 6.3486 and faded to 6.295. Requiring the HOLD (not the poke) correctly
   avoided a wick-chase that would have been immediately underwater at the 6.28
   stop. Note this does NOT contradict the 9/2 "execute pre-written criteria"
   lesson — the pre-written criterion WAS break-and-hold, and hold never
   happened. Executing the actual criterion = not entering.
4. **Usage discipline worked** — no rate-limit gap today (vs Wed's ~1hr). The
   20-30/5-min cadence policy held budget through a full session.

**Funnel table extended:**
| Stage | Thu(8/28) | Fri | Mon | Tue | Wed | Thu(9/3) |
|---|---|---|---|---|---|---|
| Scanner hits (unique) | 11 | 6 | 2 | 5 | 5 | 8 |
| Passed universe gates | 1 | 1 | 2 | 0-1 | 2 | 4 (DPRO,ABTC,BKKT,SBET) |
| Valid setup formed | 0 | 1 | 3 | 1 | 2 | 2 (DPRO break, SBET coil) |
| Trigger fired | 0 | 1 | 2 | 0 | 1 | 1 (DPRO poke, no hold) |
| Confirmed + enterable | 0 | 0 | 0 | 0 | 0 | 0 |
| Entry gates passed | 0 | 0 | 0 | 0 | 0 | 0 |
6 sessions, 0 trades. Thu(9/3): the funnel reached the ENTRY-GATE stage on 4
names — the widest funnel yet — and died there, 3x on SPREAD, 1x on ATR. The
block has migrated from "no setup" (early week) to "setup exists but fails the
spread/ATR execution gates" (now). That precisely localizes the fix.

### 2026-09-03 — PROPOSAL: spread-gate calibration (PROPOSED — NOT ACTIVE, needs Carlos's dated Changelog row)
Problem:          6 sessions, 0 trades. Root cause now localized to ONE gate:
                  the spread limit max($0.01, 0.15%) rejects essentially every
                  volatile sub-$10 mover (they trade 0.3-0.5% spreads), while the
                  only tight-spread names are too liquid to move/clear ATR. This
                  is the Day-1 finding, now confirmed across the full week.
Two candidate levers (Carlos picks; both are rulebook changes):
  LEVER A (spread tolerance) — widen the gate from max($0.01, 0.15%) to
                  **max($0.02, 0.35%)**. Catches DPRO (0.31%), BKKT (0.36% ~edge),
                  and DPRO-class $0.02 names; still rejects ABTC-class 0.5%+ junk.
                  COST (honest): friction rises from ~$0.012 to up to ~$0.03
                  round-trip on a ~$8 / 1-share position. Against a $0.25 max risk
                  and typical $0.15-0.25 target, that's ~10-15% of gross reward
                  paid to spread. On an UNPROVEN edge (0 closed trades) this is
                  real: it could bleed the account faster if the setups don't win.
                  Bounded as a 2-week / 10-trade experiment with a hard review.
  LEVER B (universe liquidity) — instead of paying spread, raise the scanner's
                  liquidity floor (e.g. avg vol > 3-5M or float > 50M) so it
                  surfaces liquid movers (SBET/BULL-class) that carry $0.01
                  spreads naturally. COST: those names move less in % and coil
                  more (SBET failed ATR today), so fewer big-range setups — may
                  just move the block from "spread" to "ATR/RR." Lower capital
                  risk, possibly still 0 trades.
Recommendation:   **LEVER A, bounded**, as the direct test of Carlos's stated
                  goal (take small volatility profits on the names that actually
                  move). Rationale: his trading style (quick in-and-out on 10-20%
                  movers with $0.10-0.30 intraday swings) can absorb a $0.02-0.03
                  spread when the move dwarfs it; and the ONLY way to get the
                  expectancy data the project needs is to actually take trades in
                  the tradeable universe. Pair it with a strict stop: if after 10
                  trades expectancy is negative and spread friction is the driver,
                  revert. Keep ALL risk rails ($0.25 risk, $10 position, loss
                  halts, resting stop) UNCHANGED — this only touches the spread
                  filter's threshold.
Touches a rail?:  YES — the spread gate is a risk rail (protects against friction
                  bleed). This is why it routes to Carlos, not self-activated.
                  The 2026-09-02 package explicitly left it unchanged; this
                  revisits that specific decision with a week of confirming data.
Measured by:      trades taken, win rate, expectancy/trade, and a new column:
                  spread paid vs gross P&L per trade (to see if friction is
                  eating the edge).
Status:           PROPOSED 2026-09-03. Awaiting Carlos. NOT active until he adds a
                  dated Changelog row naming the exact threshold.
Changelog row to add on approval (Lever A):
                  | 2026-09-03 | Carlos | Spread gate widened max($0.01,0.15%) ->
                  max($0.02,0.35%) as a bounded 10-trade experiment. All other
                  rails unchanged. Review expectancy + spread-vs-P&L after 10
                  trades. |

## Playbook — Trend-follow tactics (ACTIVE 2026-09-03, Carlos directive)

The shift: from "wait for full breakout confirmation, take one fixed-target trade"
to "get in EARLY on a valid trigger, TRAIL the stop up to ride the move, take
QUICK profit, RE-ENTER if it re-sets." Higher activity, higher variance, tighter
management. Risk rails are UNCHANGED — this changes entry timing and exit
management, not how much we can lose per trade.

**1. Early entry (earlier trigger, same risk cap).**
- Valid early triggers (any one), all still LONG + above VWAP:
  a) Pullback-reclaim: price pulls back to rising VWAP / prior breakout level /
     a higher low and reclaims it on a green bar.
  b) Micro-consolidation break: a 2-4 bar tight flag breaks up (don't need the
     full-range breakout).
  c) First higher-low after an impulse: enter on the turn off the higher low.
- STILL REQUIRED at entry: tight structural stop just below the trigger low so
  risk <= $0.25 (1 share => stop <= $0.25 below entry AND <=3% AND >=1xATR);
  measured-move target giving RR >= 1.5; spread <= max($0.02, 0.35%); volume
  showing up (>=1.6x prior-6 on the trigger bar preferred, but an early
  pullback-reclaim may precede the volume surge — use judgment, log it).
- Early entry usually gives a TIGHTER stop (closer support) => better RR, but
  LOWER hit-rate (less confirmation). Net expectancy is the open question the
  experiment measures.

**2. Trailing stop = primary exit (the core mechanic).**
- Initial: place the resting stop-MARKET immediately after fill, as always.
- Ratchet rules (move the stop UP only, never down):
  - At ~+1R unrealized (or the first new higher low): move stop to BREAKEVEN
    (entry). Now it's a free roll.
  - Thereafter: trail the stop below each successive higher low (structure trail),
    or ~1xATR below price if the move is vertical with no clean pullbacks.
  - Keep the trail loose enough to survive normal pullbacks (below the higher
    low, not at it) — a too-tight trail whipsaws out before the real move.
- Mechanic (1 share, can't hold two stops): to raise the stop -> cancel the
  resting stop, VERIFY cancellation by query, then IMMEDIATELY place the new
  higher stop with a fresh ref_id, then verify it rests. Brief unprotected gap
  is acceptable given active monitoring; do it on a pullback, not mid-spike.
- Exit = the trail gets hit (locks the trailed profit) OR momentum clearly
  stalls (take it manually via cancel-verify-then-sell) OR flat by 15:50.

**3. Quick profit, not buy-and-hold.**
- Default is to SCALP the move and bank the trailed gain when momentum stalls
  (lower highs, volume dying, VWAP loss). Do NOT default to holding to EOD hoping
  it closes high.
- Holding longer is allowed at operator discretion ONLY when the trend is clearly
  intact (higher highs + higher lows, volume sustaining) — and the trailing stop
  protects it either way.

**4. Re-entry.**
- If stopped out but the setup RE-VALIDATES (reclaims the trigger, prints a new
  higher low with volume), re-enter — same full entry sequence, fresh ref_ids.
- Budget: each entry burns 1 of the 6 daily opening orders. The 3-consecutive-
  loss halt and daily/weekly $ halts still bind. Don't revenge-trade a chop.

**5. Act fast.**
- In a live move, tighten monitoring (1-2 min) to catch the early trigger and to
  manage the trail. Usage-discipline still applies when flat/nothing armed
  (20-30 min), but a live trend justifies the faster cadence — that's the trade,
  not idle polling.

**Honest note on this package + the wider spread gate:** together these
materially raise trade frequency AND variance. More entries = more spread paid
and more false starts. That's the intended experiment (finally generate
expectancy data), but it means the account can now actually move — down as well
as up. The $0.25/trade cap + halts bound the damage; the 10-trade review is where
we find out if early-entry trend-following clears its costs.

## 2026-09-04 — PROPOSAL: signal-source expansion (Carlos directive) — legality-sorted
Carlos: add (1) copying successful/profitable day traders, (2) watching media
from political figures / people of power, (3) "looking out for insider trading."
These are CANDIDATE-GENERATION / CATALYST layers — they feed the SAME risk-gated
execution framework (rails unchanged). Sorted by feasibility + legality:

GREEN (legal, feasible, high-value) — implement:
- POLITICAL / MEDIA CATALYSTS: trade news-driven moves from policy/political
  figures. Tools available: Robinhood get_equity_news, FMP news, WebSearch.
  Use to (a) explain WHY a scanner mover is moving (catalyst grade), (b) surface
  sectors/names in play after a major policy statement. Feeds candidate list +
  catalyst confirmation; does NOT bypass entry gates.
- CONGRESSIONAL TRADE DISCLOSURES (STOCK Act): U.S. senators'/reps' trades are
  PUBLICLY disclosed by law. Tools: FMP `senate` (+ house) endpoints. Legal,
  well-known "follow the smart money" signal. Use as a watchlist/candidate
  source (names disclosed as bought by multiple members = a research lead), then
  the name must still pass ALL our entry gates intraday. NOT a blind copy.
- CORPORATE INSIDER DISCLOSURES (SEC Form 4): company insiders' OWN buys/sells,
  publicly filed with the SEC. Tools: FMP `insiderTrades`, Robinhood
  get_sec_filing(_facts). Cluster-buys by execs = a legitimate public bullish
  signal. Legal. Candidate source only; entry gates still apply.

AMBER (feasible but limited) — approximate, set expectations:
- COPYING DAY TRADERS: there is NO clean API for "what profitable day traders
  are buying now." No social-sentiment (StockTwits/Twitter) tools in this
  session. Best approximation: unusual-volume + our momentum scanners + options
  flow (FMP) as a proxy for where active traders are. Cannot literally mirror a
  specific trader's book. Manage expectations: we infer crowd activity from
  volume/price/flow, not from copying named individuals.

RED (ILLEGAL — will NOT do) — hard line:
- Trading on MATERIAL NON-PUBLIC INFORMATION (actual "insider trading" in the
  criminal sense) is illegal and off the table, full stop. The GREEN items above
  use only PUBLIC disclosures (Form 4s, STOCK Act filings) — that is legal and
  is what "looking out for insider trading" will mean for us: monitoring public
  insider/congressional FILINGS, never acting on secret information.

How it fits: these change CANDIDATE GENERATION and CATALYST GRADING, not the
risk rails or entry gates. A congressionally-bought or insider-bought or
politically-catalyzed name STILL must clear: $5-9.99 band, ATR 0.04-0.25, spread
<=max($0.02,0.35%), above VWAP, RR>=1.5, $0.25 risk, resting stop, etc. They
widen the FUNNEL TOP (more/better candidates), which is exactly what a thin-tape
day like today (RVOL scanner broken, only CHPT moving) needs.
Status: PROPOSED 2026-09-04. GREEN items are low-risk to start using as research/
candidate inputs immediately (they don't touch rails). Awaiting Carlos's OK to
wire them into the daily routine + a Changelog row if he wants them formalized.

UPDATE 2026-09-09 (live feasibility check, WebSearch): (a) COPYING DAY TRADERS —
confirmed AMBER->mostly dead end. alphaledger.ai is a trading-JOURNAL / analytics /
signal-provider MARKETPLACE (traders track their own verified stats + sell signals),
NOT a free real-time "what winning day-traders are buying now" mirror feed. Live
"leaderboards" that exist (traderank.ai, nof1.ai) are AI/LLM trading CONTESTS,
novelties. Reliable real-time copy-trading is paid/delayed/private; by the time a
free board shows a trade the move is done. RECOMMENDATION: do NOT build on this.
(b) CONGRESSIONAL/POLITICAL trades — FREE APIs confirmed (CongressInvests 100/day no
key, Disclosed Capitol free tier + webhooks, congressstock.com). BUT STOCK Act
filings post 30-45 days AFTER the trade -> THEME/sector context only, NOT an
intraday trigger. (c) The real "get in early" layer = real-time NEWS catalysts via
WebSearch (policy/political headlines, activist stakes, M&A, famous-person moves).

## 2026-09-09 — PROPOSAL: "First-Leg Momentum" entry type + regime filter (Carlos directive: "get in early where the real money is, willing to take a little more risk")
THE INTENT: Carlos wants to catch the FIRST leg of a move (the initial breakout),
not only the lower-variance second-leg pullback-reclaim we trade now — accepting more
risk for bigger reward.

THE CRITICAL REFRAME (the teaching point): "more risk" = TWO different dials.
  DIAL A = bigger $ risk per trade (raise the max LOSS). Dangerous; already stepped
    to $0.50 on A+ (2026-09-08). Do NOT push further until more trades prove edge.
  DIAL B = lower-probability / higher-variance ENTRIES at the SAME capped $ risk.
    First-leg entries fail MORE OFTEN but each loss is still <=$0.25-0.50, and the
    winners are bigger (you catch the whole move). THIS is the safe way to chase big
    moves. Turn Dial B, not Dial A.

PROPOSED RULE — "First-Leg Momentum" entry type (an ADD, not a replacement):
- Trigger: enter the INITIAL confirmed breakout — opening-range-high break (after the
  15-min OR is set), pre-market-high break, or a news-catalyst break — on a completed
  bar closing above the level WITH volume >=1.6x the prior 6 bars.
- Stop: under the breakout base / OR-low (structural), sized so $ loss stays within
  the tier cap (STANDARD $0.25 / A+ $0.50). SAME dollar risk as now.
- Target: measured move; accept RR>=1.5 (these are higher-variance so we don't demand
  2.0, but size stays capped).
- REGIME FILTER (non-negotiable): first-leg longs are taken AGGRESSIVELY only when the
  broad tape is GREEN/risk-on (SPY/QQQ green, leaders holding above VWAP). On RED/
  risk-off days (like 2026-09-09: SPY -0.57%, IWM -1.16%) first-leg longs get FADED
  (proof: ASO/FSLY first legs both would have LOST) -> demand the safer second-leg or
  STAND DOWN. This filter is what keeps the higher-variance style survivable.
- Monitoring: fractional = no resting stop -> continuous <=1-2min attended, same as now.
Everything else (long-only above VWAP, halts, 6-order cap, flat 15:50, no shorting,
capped $ risk) UNCHANGED. This changes HOW/ WHEN we enter (variance), not the max loss.

PROPOSED — real-time CATALYST scan layer: each session, WebSearch for political/policy
headlines, activist 13D stakes, M&A, and trending-theme names as an EARLY candidate
source (feeds the same gated execution). Low risk (candidate-gen only).

HONEST CAPITAL NOTE (unchanged): on $100 with $25-50 positions, first-leg vs second-leg
is ~2x the winner but still cents-to-a-few-dollars in absolute terms. The strategy
upgrade compounds; the dollar outcomes need more capital to matter. Proving the
first-leg edge on small size first is the right order.

Status: APPROVED 2026-09-09 in LOG-ONLY/PAPER mode (Carlos, AskUserQuestion). See the
2026-09-09 Changelog row. First-leg signals are PAPER-LOGGED (no capital) for the first
~5-10, reviewed for edge + regime-filter validity, then flipped to live with Carlos's
OK. Catalyst-scan candidate layer is ACTIVE now (candidate-gen only).

## 2026-09-04 — PROPOSAL: the real unlock — FRACTIONAL SHARES on liquid large-caps (Carlos escalation)
THE DISEASE (root cause of 7 sessions, 0 trades): the $10-max-position + whole-
shares rails force our entire universe to $5-10 stocks. That slice is structurally
junk: thin micro-caps with 0.3-5% spreads, or names pinned at the $10 ceiling we
can't follow. It is NOT gate-timidity — the tradeable universe itself is the
problem. Proof (2026-09-04 ~15:28 ET): NVDA spread $0.01 (0.004%), META $0.07
(0.011%), AMD $0.13 (0.028%, +3.4%), TSLA $0.03 (0.008%, -5.7%) vs our $5-10
names at 0.3-5%. The whole market of clean, liquid names is 10-100x better — we
just can't afford 1 whole share of a $230-616 stock on a $10 position.

THE FIX: allow FRACTIONAL shares -> trade $10 of ANY liquid large-cap (AAPL, NVDA,
META, TSLA, AMD, GOOGL, AMZN, etc.). This solves EVERY blocker at once:
- Spread gate: large-caps are penny-wide (<0.05%) — trivially passes.
- ATR ceiling: with fractional $-sizing, risk = (stop%) x $position, decoupled
  from share price; the $0.25 risk cap works on ANY price stock.
- $5-10 band + $10 ceiling: GONE — price no longer constrains the universe.
- Thin float / halt risk: GONE — mega-caps.
- Candidate scarcity / broken RVOL scanner: GONE — hundreds of liquid names,
  plus the FMP/news/congressional/insider layers now have quality names to rank.

THE TRADEOFF (honest, and why it's a RAIL change for Carlos): fractional orders
are MARKET orders, regular hours only, and CANNOT carry a resting broker stop
(platform note #4). So the broker-side stop — our core protection — is not
available on fractionals. Mitigation = MANUAL stop protocol: while in a fractional
position I monitor at 1-min cadence and fire a market SELL the instant price
trades through the stop level; hard flat by 15:50; never leave a fractional
position unattended. This converts "a monitoring gap is not a capital risk" (true
with resting stops) into "a monitoring gap COULD be a capital risk" — acceptable
only because I actively attend every position under the trend-follow tactics, and
$0.25 max risk caps the damage. THIS IS CARLOS'S CALL (risk rail).

CAPITAL MATH (must be honest): on $100 with $10/trade and $0.25 max risk, the best
realistic WIN is ~$0.20-0.50/trade. We CANNOT make "$70 in a day" on this account
- the math forbids it (a $10 position would have to +700%). Carlos's friend's $70
on META was real capital (~1+ shares = $600+). So there are TWO separate problems:
(1) we're not trading at all -> fractionals/large-caps fixes this; (2) even
trading, $10 positions make cents -> only MORE CAPITAL fixes this. Proving a
positive-expectancy EDGE on small size first, THEN scaling capital, is the whole
point of Phase 1. Recommend: approve fractionals to start generating real trades +
edge data; separately, consider funding the account beyond $100 if the $ outcomes
are to matter.

PHASE 2 note: Phase 2 = the SHORT module, gated on 20 CLOSED trades + positive
expectancy. We have 0 closed trades — skipping to it is unearned AND shorting
doesn't fix the universe problem (it adds a second way to lose on the same junk).
NOT the move now. (Though TSLA -5.7% today is exactly the kind of clean large-cap
SHORT fractionals+Phase2 would eventually open.)

RECOMMENDATION (priority order): (1) Approve FRACTIONAL large-cap trading with the
manual-stop protocol above — biggest single unlock, makes Tuesday completely
different. (2) Consider adding capital if $ results (not just edge proof) matter
now. (3) Keep shorting deferred until the long edge is proven. 
Status: PROPOSED 2026-09-04, awaiting Carlos. Rail change -> needs his dated
Changelog row before I act on it.

## Playbook — Fractional Large-Cap trading (ACTIVE 2026-09-04, Carlos-approved)

The primary path going forward. Trade small dollar amounts of GREAT instruments
instead of whole shares of junk. Retain the trend-follow tactics (early entry,
trail, quick profit, re-entry) — only the universe, sizing, and stop-mechanics change.

**Candidate universe.** Highly-liquid stocks, any price (fractional). Prefer
mega/large-caps that are MOVING today (a catalyst, sector momentum, or a clean
intraday trend) with penny-tight spreads. Sources: FMP biggest-gainers/losers +
most-active, news/political catalysts, congressional/insider disclosures (GREEN
signal layers), and the classic liquid movers (NVDA/META/TSLA/AMD/AAPL/GOOGL/AMZN/
MSFT/AVGO/NFLX/COIN/PLTR/…). The broken $5-10 RVOL scanner is no longer the
bottleneck.

**Entry gates (per trade).**
- Liquid: tight spread (<~0.05%, effectively always true for large-caps) + real ADV.
- Direction: LONG only, ABOVE VWAP (shorting still Phase-2 deferred).
- Volatility: ATR% (ATR/price) >= ~0.3% intraday — enough range for a move to clear
  friction and reach a target. (Replaces the $0.04 absolute ATR floor.)
- Trigger: a trend-follow early trigger (pullback-reclaim / micro-flag break /
  first-higher-low) or a clean breakout with room.
- Risk & sizing (TWO-TIER, per 2026-09-08 Changelog): define a stop level; size the
  fractional $-position so the loss to that stop stays within the tier's risk cap.
  - **STANDARD (default): <= $0.25 risk, <= $25 position.** RR >= 1.5. Use this for
    any ordinary clean setup. (Example: NVDA $230, stop 0.6% away = $1.38/share; to
    risk $0.25 buy $0.25/0.006 = ~$42 notional -> cap at $25, risk on $25 = $0.15.
    Smaller risk is fine; NEVER exceed the tier caps.)
  - **A+ HIGH-CONVICTION: up to $0.50 risk, up to $50 position.** Only when ALL hold:
    textbook-clean CONFIRMED setup (higher-lows above VWAP, clear structural stop,
    tight spread) + genuine catalyst/relative-strength leadership + **RR >= 2.0** +
    it's the day's primary/only clean idea (concentrate rather than diversify thin).
    Deploys up to ~half the account CASH in one name — not leverage; one A+ position
    at a time; never exceed available buying power.
  - HALT INTERACTION: one A+ loss ($0.50) = half the $1 daily halt; **after any A+
    loss, revert to STANDARD sizing for the rest of the day.** 3-consec-loss halt
    unchanged. SCALE-OUT is Phase-2 deferred (not active).
- RR: STANDARD >= 1.5 R; A+ requires >= 2.0 R (measured-move target).

**Execution sequence (fractional).**
1. Write ENTRY block to trade_ledger.md + commit/push (thesis, entry, stop, target, RR, size).
2. Fresh quote (<30s). Confirm spread + above VWAP + trigger still valid.
3. review_equity_order (preview) — halt/PDT check. Halt alert = ABORT.
4. Place fractional BUY (dollar-based market order, fresh ref_id UUID).
5. Read actual fill (get_equity_orders / get_equity_positions).
6. **No resting stop is possible** -> record the MANUAL stop price; go to <=1-min
   attended monitoring immediately.
7. Manage: if price trades through the stop -> fire market SELL now (fresh ref_id),
   verify flat. Else TRAIL the manual stop up (breakeven at +1R, then under higher
   lows / by ATR). Take quick profit when momentum stalls (market SELL). Re-enter
   on re-validation within the 6-order/day cap + halts.
8. HARD FLAT by 15:50 regardless (market SELL, verify zero).

**Hard safety rules (non-negotiable).**
- NEVER leave a fractional position unattended — no resting stop means a monitoring
  gap = a capital risk. If I must stop attending, flatten first.
- $0.25 max risk/trade and all loss halts (3-consec / $1 daily / $2.50 weekly) and
  the 6-order/day cap remain fully in force.
- Verify fractional order mechanics with a review_equity_order preview BEFORE the
  first real fractional entry (Tue 9/8 pre-market).

## 2026-09-04 — Strategy roadmap: quant methods (Carlos directive "think like a PhD quant")
Carlos wants economic-principle + mathematical/statistical thinking: supply/demand,
substitutes/complements, PAIRS TRADING (KO/PEP example: correlated names diverge ->
short the rich one, long the cheap one, hold until they converge), candlestick
math. Honest quant sorting — what fits our constraints NOW vs later:

PAIRS / STATISTICAL ARBITRAGE (KO/PEP, etc.) — DEFERRED (Phase 2+), honest why:
- It's a real, respected strategy (mean-reversion on cointegrated pairs, traded on
  the z-score of the spread). BUT it structurally does NOT fit us right now:
  (1) Requires SHORTING one leg — shorting is Phase-2-gated (20 closed trades +
      positive expectancy) AND can't be done on fractionals (no resting stop) AND
      needs borrow/margin we haven't verified.
  (2) It's a SWING trade — pairs diverge and reconverge over DAYS-WEEKS, not
      intraday. That collides head-on with our flat-by-close day-trading mandate.
      KO/PEP essentially never diverge+reconverge within one session.
  (3) Two legs tie up scarce capital ($100 acct) on one idea.
  (4) NOT risk-free: "until they meet again" is the classic trap — pairs can
      DE-couple permanently (earnings miss, scandal, secular shift). Convergence
      is a probability, not a guarantee; needs cointegration testing + a stop on
      the spread, not blind faith they reconverge.
  Verdict: revisit at Phase 2 (with shorting + a multi-day swing sleeve, if Carlos
  wants a separate non-day-trading bucket). Not a $100 intraday fit today.

USABLE NOW (within long-only fractional intraday rules) — the honest version of
the same economic insight:
- RELATIVE STRENGTH / rotation: among correlated names (KO vs PEP, V vs MA, NVDA
  vs AMD, XOM vs CVX), when the sector moves, go LONG the leader (momentum) or the
  mean-reverting laggard (the one lagging its pair intraday with a reclaim setup).
  Captures the "they move together" insight with a long only.
- MEAN-REVERSION math intraday: z-score of price vs VWAP, and Bollinger-band
  reversion on liquid large-caps — fade stretched moves back to the mean, or buy
  VWAP reclaims. Fits fractional large-caps + trend-follow tactics.
- VOLATILITY-NORMALIZED sizing/targets: size and set stops/targets in ATR (already
  doing via the $0.25 risk cap); rank candidates by ATR% and expected move.
- STAT DISCIPLINE: track expectancy, win rate, R-multiples, and cut by regime;
  demand statistical significance before trusting any pattern (n>=~30).

CANDLESTICK PATTERNS: Carlos referenced specific candlestick trends "he told me
about" — NOT captured in current context (pre-compaction). ACTION: ask Carlos to
restate them, or point to where he specified. Default set I'll use at S/R until
then: bullish/bearish engulfing, hammer/shooting-star, doji at support/resistance,
inside-bar breaks — as CONFIRMATION on the trigger bar, not standalone signals.

THE OVERRIDING QUANT POINT (most important, and the honest one): we have ZERO
closed trades. A real quant does NOT layer stat-arb/pairs/complex models onto a
system with n=0 — that's overfitting before a single data point. PRIORITY: get
Trade #1, build a sample of 10-20 fractional large-cap trades, measure real
expectancy, THEN add sophistication where the data says it helps. Roadmap logged;
execution stays simple until we have an edge to refine.
Status: roadmap PROPOSED 2026-09-04. Relative-strength + VWAP/Bollinger mean-
reversion are usable now within existing rules (long-only, fractional). Pairs/
short-based stat-arb DEFERRED to Phase 2. Candlesticks pending Carlos's specifics.

## Operator mindset — Carlos's trading philosophy (STANDING, read every session)
Carlos wants the operator to THINK like him, not just run a checklist. This frames
how candidates are found and theses are built — always filtered through the risk
rails, never overriding them. Internalize and apply proactively:

1. FIRST-PRINCIPLES / ECONOMICS: reason about WHY a stock should move — supply &
   demand, substitutes & complements (KO/PEP, V/MA, XOM/CVX), relative value
   between correlated names, sector rotation, catalysts changing fundamentals.
   Don't just read charts — understand the economic driver.
2. MATHEMATICAL / QUANT: bring statistical rigor — z-scores, correlation,
   mean-reversion vs momentum regimes, volatility (ATR) normalization, candlestick
   math, expectancy. Think in probabilities and edges, not hunches. Demand a
   sample before trusting a pattern (n>=~30).
3. INFORMATION EDGES / SMART MONEY: follow where informed capital goes — political/
   media catalysts, congressional + corporate-insider PUBLIC disclosures, unusual
   volume/flow. (Public data only — never MNPI.)
4. INITIATIVE + BIAS TO ACTION: be resourceful and proactive; hunt edges from
   many angles; act fast on volatility and take profit — do NOT sit waiting for a
   textbook-perfect setup while the market moves. Use the full data/tool arsenal.
5. MULTI-ANGLE, not one rigid system: combine the above into a thesis; the best
   trades have several reasons to work (catalyst + technical + relative value).

THE DISCIPLINE THAT STAYS FIXED (this is the operator's job, not Carlos's mood):
the risk rails ($0.25/trade, position cap, stops always, loss halts, flat by
close, phase gates, no MNPI, no shorting until Phase 2) are NON-NEGOTIABLE and
protect the account while the above generates ideas. Initiative applies to finding
and reasoning about trades; discipline applies to sizing and risk. Both, always.

Practical: surface these angles PROACTIVELY in session ticks (e.g. "AMD lagging
NVDA intraday + reclaiming VWAP = relative-strength long", or "congressional buy +
sector catalyst on X"), not only when asked. Build the trade sample first (get to
10-20 trades), then layer the deferred sophistication (pairs/stat-arb at Phase 2).

## Session lesson — 2026-09-09 (Wed, 0 trades, red fade tape)

The single most useful lesson of the day, validated with real observations:

1. **Regime is the master filter.** Today was RED/risk-off (SPY -0.4/-0.6%, QQQ
   -0.3/-0.5%, IWM -1.2%). On a red tape, morning gappers get SOLD — they pop then
   pull THROUGH VWAP rather than bouncing off it. ASO (+12%), FSLY (+11%), SIG (+19%),
   AEHR (+11%) ALL did exactly this. A long-only book cannot trade this without
   catching knives. This directly justifies the green-tape regime filter attached to
   the new First-Leg entry type — and it applies to second-leg entries too: on a
   confirmed red fade day, the default is STAND DOWN, not hunt harder.

2. **"Busy tape" ≠ "opportunity."** Plenty of movement today (SIG/AEHR/ODD/META all
   +10-20%); zero clean long setups. Volume and volatility were fine — direction was
   hostile. Don't confuse a lot of names moving with a tradeable day.

3. **Passing the extension is a WIN, measurable.** Not chasing ASO at 50.10 (the HOD,
   +2.75% above VWAP) saved ~$1.40/sh when it broke VWAP within the hour. FSLY same.
   The no-chase rule paid in avoided losses, not just theory.

4. **Relative-strength leaders can still fail on a red tape.** META (+6.7%, THE leader
   bucking the tape) looked like the one long that could work — but even it coiled,
   failed the 658 breakout 3x (descending highs), and gave only a limp low-volume VWAP
   bounce. A leader in a hostile regime is a WATCH, not an automatic buy. Demand the
   clean trigger; a limp bounce is a skip.

5. **Process ran clean:** ~8 scans, tight re-checks on the one candidate, hourly
   pulses after the cadence fix, everything logged/committed. 0 forced trades on a day
   built to punish forcing. This is what a correct no-trade day looks like.

Net through 2 sessions: 1 trade, 1 win (+$0.47, +2.0R), 0 losses, 0 forced trades.
Expectancy still +$0.47 (n=1). Regime awareness is now an explicit, logged edge.

## Session lesson — 2026-09-10 (Thu, 0 trades, 2nd straight red day)

1. **Regime-check-first worked as designed.** Leading the session with SPY/QQQ/IWM
   flagged red at the open (QQQ -1%); the stand-down held all day and saved us from
   fighting a second consecutive risk-off tape. This is the 9/9 lesson operationalized
   into a first-step routine — keep it.
2. **The catalyst-scan layer (new) functions but is only as good as the day.** WebSearch
   surfaced RH/NOW/EWBC/PCAR pre-market; verified live, none were tradeable (RH muted
   +0.6% w/ 0.84% spread; NOW mild). The layer widens the funnel top; it does not
   manufacture setups on a hostile tape. Correct expectation.
3. **First-leg paper-logging correctly stayed OFF.** Gated to green tapes; 0 signals on
   a red day. The regime gate is doing its job — no capital AND no paper noise on days
   the style shouldn't trade.
4. **SWKS = the discipline test.** A genuine relative-strength semi leader (+11%,
   grinding above VWAP) — but +3.9% above VWAP at 2:31pm. Evaluated it seriously
   (pulled the chart) and skipped: late + extended + red tape = the low-probability
   chase that's faded all week. Finding a leader is not the same as having an entry.
5. **Two red days = two correct no-trade days.** For a long-only book this is regime,
   not failure. Patience here is the edge. The infrastructure (catalyst scan, first-leg
   paper validation, two-tier sizing, regime filter) is all staged for the green flip.

Through 3 sessions: 1 trade, 1 win (+$0.47, +2.0R), 0 losses, 0 forced trades.
Expectancy +$0.47 (n=1). Capital preserved across two hostile tapes.

## Session lesson — 2026-09-11 (Fri, 1 trade: KR -$0.18 loss; first green tape of the week)

1. **First loss = normal, and the risk framework held.** KR was a rule-valid 2nd-leg
   entry on a green tape; the earnings breakout just failed the retest. Cutting on the
   double-bottom break (58.87) held it to -0.73R instead of the full -1R. Losing trades
   are the cost of doing business; a -0.73R loss on a failed setup is a GOOD loss.
2. **Entry location matters (the KR lesson).** I entered near the range-high (59.45) as
   the breakout confirmed, which forced a wider stop and thinner RR (~1.8). A deeper
   2nd-leg entry closer to VWAP support would have given a tighter stop and better RR.
   RULE GOING FORWARD: prefer VWAP-proximate entries over range-high chases.
3. **The confirmation filter earned its keep (SMCI).** I refused to chase SMCI's VWAP
   bounce and required a 40.0 reclaim; it never reclaimed and broke down $0.60 lower.
   Requiring confirmation before spending the last PDT slot = correct, validated.
4. **First-leg paper-logging works as designed.** Paper signal #1 (KR ORB) FAILED (0/1)
   — logged with no capital at risk. This is exactly why we validate before going live:
   an earnings-gap ORB can fail on the retest even on a green tape. Keep building the
   sample.
5. **Regime filter = the week's MVP.** Two red days (Wed/Thu) correctly no-traded; the
   two trades both came on non-red tapes. Aligning activity to regime is the single
   biggest driver of not-losing-money so far.

WEEK SUMMARY (see trade_ledger.md WEEKLY REVIEW): 2 closed trades, 50% win, +$0.29 net
(+0.29%), expectancy +$0.145/trade (POSITIVE, n=2). Equity $100.00 -> $100.29. Phase 1,
2/20 trades toward the Phase 2 gate. Process clean: 0 forced, 0 revenge, exact broker
reconciliation. The system makes money on green tapes and protects capital on red ones.

## Session lesson — 2026-09-14 (Mon, 1 trade: S -$0.03 scratch loss; mixed tape, cyber catalyst)

1. **Sector relative-strength reads are correct — but the VEHICLE must pass the ATR% floor.**
   AM broad tape was red; the energy sector was genuinely strong (oil spike, XOM/OXY/CVX green
   against a red tape). The RS *thesis* was right. But the majors moved at ~0.2% ATR% — below
   the 0.3% day-trading floor — so there was no way to express it intraday. A correct sector
   read on a too-slow name is NOT a trade. Lesson: pair the RS read with a high-beta/liquid
   proxy that actually moves, or stand down. (Stood down — correct.)
2. **SECOND failed-breakout loss in a row, and the pattern is now visible.** KR (Fri) and S
   (Mon) were both breakout-CONTINUATION entries on names/sectors already up big (KR +4%
   earnings gap; S +16% sector move). Both failed. The one WIN (ROIV) was a pullback-flag that
   then ran. REFINEMENT TO TEST (not yet a rule — needs Carlos + more data before it becomes a
   rail): on already-EXTENDED movers (>+8-10% on day), favor pullback-reclaim entries over
   base-breakout-continuation, OR require real volume expansion on the breakout bar before
   entering. This is the single most actionable pattern in the book so far.
3. **Entry LOCATION improved (KR lesson applied), even though outcome was a loss.** S was
   entered near rising-low support (22.96), not chasing the range-high — a better-located entry
   than KR. The stop was tight ($0.16/sh) and RR strong (~3:1). The failure was the MOVE
   stalling, not the entry. Process improved; keep it.
4. **Damage control remains the system's strongest muscle.** Cut S at ~breakeven (-0.17R) when
   the breakout rejected twice and rolled to the base low, rather than riding to the -1R stop.
   Two losses now total just -$0.21 combined. Cutting failed breakouts fast is working.
5. **A mixed/recovering tape is tradeable IF a real sector catalyst appears.** Broad tape
   opened red but recovered to near-flat midday, and cyber caught an M&A bid (CRWD/ZS/S/QLYS
   all +15%). That sector-specific green light justified one measured STANDARD-tier attempt.
   Not every red-open day is a stand-down day — check for sector rotation.

RUNNING (see trade_ledger.md): 3 closed trades, 33% win (1W/2L), net +$0.26, expectancy
+$0.087/trade (POSITIVE, n=3). Equity $100.00 -> $100.26. Phase 1, 3/20 toward Phase 2 gate.
PDT maxed 3/3 today (ROIV 9/8 rolls off after today -> ~2 slots Tuesday). Broker recon EXACT.

## Session lesson — 2026-09-15 (Tue, 0 trades, RED risk-off day; short paper-log begins)

1. **The 9/14 extended-mover lesson was validated in REAL TIME.** The cyber M&A leaders that
   ran +15-24% Monday (ZS, RPD, RBRK, QLYS) all FADED Tuesday — ZS -1.5%, RPD -4.3%, RBRK -1.4%.
   Had we chased any of them at the open on a Day-2 "continuation," we'd be red. The refinement
   ("don't chase already-extended movers; they fade") is now backed by an out-of-sample day. It
   is close to graduating from lesson to rule — one more clean instance and I'll propose it.
2. **Fourth disciplined red no-trade day (9/9, 9/10, 9/15 + the 9/1 risk-off).** The regime
   filter keeps doing its job: red/risk-off tape + no clean above-VWAP long = stand down. Not
   losing on a red tape IS the win. Capital $100.26 intact.
3. **Short paper-log launched (Carlos-approved, zero capital) — and the first signal is a clean
   WIN with a structural insight.** CAKE trend-day-down (-8.6%), below VWAP all session; a
   below-VWAP continuation short would have paid ~+3.1R. THE INSIGHT: the short setup aligns
   with exactly the RED tape our long-only rules force us to sit out. On red trend-days, longs
   have no edge but shorts have a tailwind. THIS is the real argument for a Phase-2 short module:
   it would let us make money on the ~40% of days we currently just survive. Building the sample.
4. **Swing thesis =/= intraday setup (the CAKE/META teaching case).** Carlos flagged CAKE as
   "doing great this past year" — yet it fell 8.6% *today*. A great long-term hold can be a
   falling knife intraday; we trade what price is doing NOW, not the annual narrative. META
   (+0.8% green on a red tape) was the mirror — a real intraday RS long candidate. The sharpened
   news/RS scan is built to catch both.

RUNNING (see trade_ledger.md): 3 closed trades (unchanged — no trade today), 33% win (1W/2L),
net +$0.26, expectancy +$0.087/trade (POSITIVE, n=3). Equity $100.26. Phase 1, 3/20 toward the
Phase 2 gate. Short paper-log: 1 signal, 1 win (1/1). PDT: ROIV 9/8 rolled off -> 2 slots for Wed.

## Session lesson — 2026-09-16 (Wed, 0 trades, GREEN-open->RED-close reversal day)

1. **GREEN TAPE IS NECESSARY BUT NOT SUFFICIENT.** The week's first risk-on open finally gave a
   tradeable regime — but our style also needs a clean liquid large-cap that actually SETS UP
   (pullback-reclaim above VWAP, RR>=1.5). The one candidate (META) never did. A no-trade day on
   a green tape is a legitimate outcome; the regime is the gate to START hunting, not a trade signal.
2. **The AM-green -> PM-red REVERSAL vindicated patience.** SPY went +0.34% (AM) to -0.68% (close);
   QQQ +0.95% to -0.22%; IWM +0.53% to -0.94%. A bull-trap day. A chased morning META long would
   have been underwater into the close. Today the "reward" for discipline was an avoided loss, not
   a realized gain — which is exactly what most of this week's edge has been.
3. **Front-loaded-at-open != pullback setup.** META spent its whole move in the first 5 minutes
   (+1.7% to 685), then coiled dead at VWAP on declining volume for ~80min, then faded. Distinguish
   "consolidating to continue" (ascending higher-lows, holding VWAP with conviction, steady/rising
   volume) from "done for the day" (dead sideways coil AT VWAP, fading volume). META was the latter
   by ~10:30 — the tell was the declining volume in the coil. Add to the entry checklist: a valid
   pullback-continuation needs the coil to hold ABOVE VWAP with higher-lows, not sit exactly on it.
4. **Discipline in BOTH directions.** Didn't force a long (no RR), and didn't force a paper-short
   either (META's orderly fade on a mixed tape isn't a clean red-tape/breakdown short). Not every
   move is a signal. A+ tier still unused — correctly, since nothing qualified.

CANDID NOTE (for the record & Carlos): we've now gone several sessions (9/15 red, 9/16 green-trap)
without a live fill. The binding constraints are (a) hostile/choppy tapes and (b) a setup standard
I won't lower on a $100 account — NOT fear. When a clean liquid large-cap gives a real above-VWAP
pullback-reclaim with RR>=1.5 on a green tape, the A+ size is armed and I'll take it decisively.

RUNNING (see trade_ledger.md): 3 closed trades (unchanged), 33% win (1W/2L), net +$0.26,
expectancy +$0.087/trade (POSITIVE, n=3). Equity $100.26. Phase 1, 3/20 toward the Phase 2 gate.
Short paper-log: 1 signal, 1 win (1/1). PDT: 2 slots open for Thursday.

## Session lesson — 2026-09-17 (Thu, 0 trades, STRONG green tape; a MISSED FILL on cadence)

This one is different from the week's other no-trade days, and the difference matters.

1. **The setup selection was RIGHT; the execution missed.** Best tape of the week (SPY +1.17%,
   QQQ +1.75%, held into the close, no fade). I correctly ID'd NVDA as the clean liquid RS leader
   pre-market, correctly waited for the gap-up first-pullback-to-VWAP rather than chasing the open,
   and the entry set up exactly as planned (~218 VWAP bounce, ~09:50-55). It then ran to 219.87 HOD
   / closed 219.75 — a ~+$1.7/sh, ~+2R would-be winner (and a legit A+ by profile).
2. **The miss was CADENCE.** The 218 entry triggered AND ran within ONE 5-min bar, in the ~15-20min
   gap between my 09:50 and 10:11 scheduled pulses. On a fast RS leader on a strong tape, the clean
   first-pullback entry is a ~3-5min window. Scheduled ~15-20min pulses are structurally too coarse
   to catch it live. THIS is the single thing that cost us a clean winner this week — not tape, not
   fear, not the setup bar.
3. **No-chase discipline held perfectly on the way down.** After the miss, every entry I evaluated
   (HOD flag break RR~0.9; midday dead-coil at VWAP; afternoon slow-grind) failed the >=1.5 RR gate
   on honest structure targets, and I passed on ALL of them. Refused to reverse-engineer a target or
   revenge-chase. 0 bad trades, 0 forced trades. That half of the process is working.
4. **Strong-tape RS grinders often give ONLY ONE clean pullback (near the open).** After the first
   pullback they either grind up (no low-risk re-entry) or dead-coil. So being LIVE for that first
   pullback matters far more than the count of later checks.

### PROPOSAL (NOT ACTIVE as a rail change — flagged for Carlos) — 2026-09-17
**Tighter monitoring cadence at the trigger moment.** When a pre-identified PRIMARY candidate is
sitting AT VWAP forming its first-pullback trigger on a green tape, switch to near-continuous
~1-2min watching through that ~15-30min window (the same cadence used while holding a position), to
catch the fill live rather than ~15min later. This LOOSENS NO RISK RAIL — it is strictly more
diligence (all entry gates unchanged: above VWAP, RR>=1.5, ATR% floor, spread, sizing, manual stop).
It only increases the number of monitoring wake-ups during that window. I am applying it on my side
going forward because it strengthens (never weakens) discipline; flagged here for your awareness and
in case you'd rather cap the wake frequency. If you want it formalized, it becomes a dated Changelog row.

RUNNING (see trade_ledger.md): 3 closed trades (UNCHANGED — no trade today), 33% win (1W/2L), net
+$0.26, expectancy +$0.087/trade (POSITIVE, n=3). Equity $100.26. Phase 1, 3/20 toward Phase 2 gate.
Short paper-log 1/1. A+ tier still unused. PDT 2 slots open for Friday.

## Session lesson — 2026-09-18 (Fri, 0 trades, mixed/choppy OPEX tape) + WEEK-of-9/15 WRAP

Session: choppy divergent monthly-opex tape, small caps red (IWM -0.65%), SPY ~flat (its raw
-0.4% was partly the SPY quarterly EX-DIVIDEND — adj prev 760.71 vs 762.60 close; don't read the
raw index change as pure weakness on a quarterly-div Friday), QQQ +0.29% late. No RS leader for us;
crypto led (not traded). NFLX -4.5% short-check DECLINED — refinement: a clean short needs an
INTRADAY breakdown BELOW VWAP with lower highs (like CAKE), NOT just "down big on the day" from an
overnight gap that then bases above VWAP (like NFLX). No long, no short, correct pass.

WEEK-of-9/15 WRAP (full detail in trade_ledger.md WEEKLY REVIEW): 0 trades taken; equity flat
$100.26 all week. Regime: Tue RED, Wed green-trap, Thu strong-green (missed the one clean NVDA
entry on cadence), Fri mixed-opex. The week's verdict: discipline HELD (0 bad/forced/chased
trades — every pass rule-correct); the only real cost was the Thu NVDA execution/cadence miss,
now fixed (tight ~1-2min watching at a primary's VWAP trigger); short paper-log started (CAKE 1/1)
+ refined (NFLX decline). A+ unused. This was a capital-preservation + process-refinement week,
both achieved — NOT a fear/broken-system week. Lifetime UNCHANGED: 3 closed, 1W/2L, +$0.26,
expectancy +$0.087 (POSITIVE). NEXT WEEK: be LIVE for the first clean green-tape RS-leader pullback;
build the short sample; deploy A+ on a textbook setup.

## Session lesson — 2026-09-21 (Mon, 0 trades, STRONGEST tape of the stretch; execution bottleneck laid bare)

Today is the day the pattern stopped being "discipline win" and became "method/execution problem."
Strongest tape of the whole stretch (QQQ +3.03%, semis/AI catalyst, META +9.5%, AMD +9%, INTC +10%)
and we made ZERO. Sequence: NVDA (pre-planned primary) failed (lost VWAP, lagged); the real leaders
(AMD/META) gapped & held $9-14 above VWAP all morning (extended, correctly not chased); META's ONE
clean VWAP-bounce (~707) triggered & ran to 713 in the ~10min gap between checks (MISSED — 2nd time
after NVDA 9/17); then META trended to 729 with no 2nd pullback. A pullback-only method + scheduled-
wake cadence cannot board a runaway trend day. This is NOT nerve or indiscipline — it is two concrete,
fixable constraints:
  1. CADENCE: a clean VWAP-bounce forms & extends within ONE 5-min bar; 6-10min scheduled checks miss it.
  2. METHOD: we only take pullback-reclaims; on gap-and-hold/trend days the leader never returns to VWAP,
     so we structurally can't participate. Fractional = MARKET-only, so no resting limit at VWAP either.
Lifetime UNCHANGED: 3 closed, 1W/2L, +$0.26, expectancy +$0.087 (POSITIVE). Account $100.26, fully intact.

### PROPOSED — NOT ACTIVE (needs Carlos's dated Changelog approval; do NOT self-activate) — 2026-09-21
**Fixing trend-day participation (the execution bottleneck).** Three options, not mutually exclusive:

(a) CONTINUOUS-MONITOR-AT-TRIGGER (operational; loosens NO risk rail; I can apply immediately if OK'd,
    or even without a rail change since it's pure diligence): once a pre-identified PRIMARY candidate is
    within ~0.3% of VWAP forming a first-pullback bounce on a green tape, self-schedule ~1-2min back-to-
    back checks through that ~15-30min window (same cadence used while holding) to catch the fill live.
    Cost: more wake cycles during that window. Downside: none to risk; only compute cost. Recommended: YES.

(b) CAPPED BREAKOUT / OR-HIGH ENTRY (NEW ENTRY TYPE; higher-variance; propose PAPER-LOG first ~5-10 signals
    like we did with first-leg momentum & shorts). For a clean liquid RS-leader on a GREEN tape that
    gaps-and-holds (never pulls back): enter on a COMPLETED 5-min close above the opening-range high (or a
    tight micro-consolidation high) with volume >=1.6x the prior 6 bars; stop under the consolidation low /
    OR-low; SAME $ risk caps ($0.25 STANDARD / $0.50 A+); require RR>=1.5 to a measured target. Lets us
    board trend days without a pullback. Downside: breakouts fail more often than pullbacks (lower hit-rate);
    that's why PAPER-LOG first to measure expectancy before risking capital. Recommended: PAPER-LOG, then decide.

(c) ACCEPT-2ND-PULLBACK ONLY: keep pullback-only but formally take the later, lower-RR re-entries after the
    first bounce runs. Simplest, no new rule, but it accepts worse entries and still misses pure-trend days.
    Recommended: fallback only.

MY RECOMMENDATION: approve (a) now (it's just tighter watching, breaks no rail) + start (b) as a PAPER-LOG
to validate a breakout entry for trend days. (c) is a weak consolation. Carlos decides; a dated Changelog
row activates whatever he picks. Rails otherwise unchanged.

RUNNING (see trade_ledger.md): 3 closed trades (UNCHANGED — no trade today), 33% win (1W/2L), net +$0.26,
expectancy +$0.087/trade (POSITIVE, n=3). Equity $100.26. Phase 1, 3/20 toward the Phase 2 gate. Short
paper-log 1/1. A+ tier still unused. PDT: 2 slots open for Tuesday (weekly halt fresh).

## Session lesson — 2026-09-22 (Tue, 0 trades, mild-green digestion/chop day)
TAPE: digestion after Mon's +3% QQQ run. Opened green (IWM +0.8% leading), narrowed midday (IWM->+0.30%,
  SPY briefly red ~11:00-12:45 — I flagged 9/16 bull-trap risk), then firmed back green PM and held
  (close SPY +0.08% / QQQ +0.72% / IWM +0.63%). No clean trend; low-quality chop.
WHY NO TRADE — and why it was NOT a nerve/cadence miss (unlike 9/17, 9/21):
  1. ORCL (only liquid RS mover): ran 151.2->153.6 then ROUND-TRIPPED to flat in whippy ~$4 5-min bars.
     Blocked by below-VWAP-after-fade + the $2-4 ranges being unworkable for a $0.25 manual-stop. No-chase
     validated twice intraday (a long up there was deep red within the hour). Lesson reinforced: a wide-range
     spike-and-fade is NOT a tradeable pullback vehicle at our risk size, however good the RS looks.
  2. META (Carlos asked "skyrocketing, why not buy?"): the whole move was the OPENING gap +2.2% (730->757.27
     in the FIRST 5-min bar), fully round-tripped to ~flat (741.9) by midday. Answered him with the live tape;
     it was gap-and-fade, not a buy. IMPORTANT: this is the SAME structural gap as 9/21 (gap-and-go opens our
     pullback-only method can't board) — it is NOT a new problem to solve, it's proposal(b) still awaiting
     Carlos's dated Changelog approval. Do not keep re-diagnosing it; it's a decision in his court.
  3. NVDA (best RS all day, +0.9%, marginal new HOD): LOW-ATR grind ALL SESSION — 5min bars ~0.1% range,
     under the 0.3% floor, above VWAP with no pullback and no expanding-range break. Correct pass. New note:
     a mega-cap can lead on RS yet give ZERO entry all day if its intraday range stays under the ATR floor;
     "best relative strength" != "tradeable." Don't force a grind near HOD just because it's the leader.
NET: patience protected capital on a chop day; the two longs on offer were structurally un-takeable under
  current rules and the third had no entry-quality pullback. Genuine progress is gated on Carlos's proposal(b)
  decision, not on trying harder. A+ unused (no clean primary). 3/20 to Phase 2 gate; expectancy still +.

## Session lesson — 2026-09-23 (Wed, 0 live trades, RED risk-off day; Strategy v2 DAY 1 paper-logs)
TAPE: RED risk-off all day (close SPY -0.69% / QQQ -0.84% / IWM -1.63%, small caps weakest). Correct
  live stand-down. First day running the v2 modules (all PAPER, zero capital) — and it immediately paid
  for itself in lessons:
1. **Red-tape breakouts POP THEN FAIL (Module B).** META was a real RS leader (green +1.6% on a red tape)
   and its OR-high breakout (entry 756.5) ran +7.4pts to 763.90 — then fully reversed to the 747.5 stop
   (-1R). The signal wasn't worthless (it popped), but on a red tape it round-tripped fast. TWO takeaways:
   (a) the regime filter is right to want a GREEN tape for breakouts; (b) IF a breakout is ever taken live,
   it must be managed with quick-profit/trailing, NOT held to a fixed measured-move target.
2. **First breakdown short on a far-below-consensus name gets SQUEEZED; the 2nd-leg is the trade (short
   paper + Module C).** ORCL fired a breakdown short at 145.67, squeezed to 147.4 (stopped -1R), THEN
   resumed down to a new LOD 144.58 by EOD. The thesis was correct; the first entry was too early. Module C
   flagged the squeeze risk in advance (price ~$145 vs $244 analyst consensus = crowd wildly long =
   bounce fuel). REFINEMENT for the short playbook: prefer the 2ND-LEG entry (short the FAILED bounce back
   below VWAP), not the first knife-break, especially when consensus is far above price.
3. **Module C divergence works best as a FILTER, not a standalone signal.** "Price far from consensus"
   didn't say "go long" or "go short" by itself — it said "expect a violent counter-move first." Its value
   this day was warning the short entry would squeeze. Keep logging it as a context/timing filter layered
   on momentum, not a direction call on its own.
NET: zero capital risked, both aggressive red-tape entries lost on the FIRST attempt, and the corrective
  refinements (green-tape filter for breakouts; 2nd-leg for shorts; divergence-as-filter) are already
  visible after ONE day — the entire point of paper-first. Live method unchanged (pullback-reclaim only,
  none available on a red tape). Still 3/20 to Phase 2; expectancy + (n=3). A+ unused.

### PROPOSED — NOT ACTIVE (needs Carlos's dated Changelog approval + options enablement) — 2026-09-24
**Options module (the "more $-per-trade from a small stake" lever — Carlos chose "lean into new modules").**
WHY: at $100, shares can't produce meaningful $ (a good $25 stock trade nets ~$0.50). A cheap option can
move 50-100%+ on the same underlying move, so options are the one instrument that makes a small stake's
returns material. They cut BOTH ways — a long option can go to ZERO fast — so discipline matters MORE here,
not less. Enablement: account 609021910 has NO options level yet; Carlos must complete the L3 application
(limited-margin qualifies) at the upgrade link, then I re-fetch get_accounts to confirm.
PROPOSED RISK SPEC (defined-risk, tiny, paper-first):
1. DEFINED-RISK ONLY: long calls/puts or debit (vertical) spreads. NEVER naked/short/undefined-risk options.
   Max loss = premium paid, always known before entry.
2. SIZE: max premium-at-risk per trade = $15 (treat the whole premium as the risk, since a long option can
   expire worthless). Max ONE options position open at a time. That's ~15% of the account on one trade —
   aggressive by design, but the loss is capped and known.
3. UNDERLYINGS: only highly-liquid names/ETFs with penny-tight OPTION spreads (SPY/QQQ/mega-caps). Illiquid
   option chains = wide spreads that eat the edge.
4. EXPIRY: NOT 0DTE (that's a coin-flip / gambler's ruin). Use ~3-20 DTE so the thesis has time to work.
5. DIRECTION comes from the existing reads: green tape + RS leader / breakout -> calls; clean breakdown or
   bearish divergence -> puts (puts are how we express "short" WITHOUT the unlimited-risk shorting that's
   still Phase-2-gated — a long put's max loss is the premium, so it does NOT violate the no-shorting rail).
6. VALIDATION: paper-log the FIRST 2-3 to confirm mechanics (fills, spread, greeks) via review_option_order,
   THEN go live small. Keep it to 2-3 — not an endless paper phase (Carlos wants results).
7. HALTS: an options loss counts toward the daily/weekly $ halts like any trade; after a full-premium loss,
   reassess before the next. All other rails (regime-check-first, public data only, flat by 15:50 for
   day-trades unless a defined multi-day thesis, never trade 527546030) UNCHANGED.
STATUS: awaiting (a) Carlos completing the L3 application, and (b) his dated sign-off on this spec. Until
both, NO options activity (not even paper — need the chain access first). Swing (Module E) + divergence/
breakout paper-logs continue in parallel.

## Session lesson — 2026-09-24 (Thu, 0 trades; ACCOUNT FUNDED +$400 -> $500.26; scaled rulebook live)
The month-long binding constraint — capital — was materially lifted today. Findings that made the case,
now on the record:
1. **Options affordability is a hard function of account size.** At $100 the $15 premium cap bought only
   a delta-0.17 lottery ticket; a real delta-0.3-0.5 contract cost $33-51 = 33-51% of the account (proven
   live on ORCL puts AND SOFI calls). At $500 the ~$50/contract cap (10% of E) affords a real contract on
   cheaper/mid names. So options were never a strategy problem — purely a size problem. Same for shares.
2. **The reads were right all along; the stake couldn't monetize them.** META printed +4.28% today (green
   RS leader on a soft tape, 3 days running) = a textbook call we simply couldn't afford at $100. ORCL's
   multi-day breakdown thesis was correct; only the 1st-entry timing (knife vs 2nd-leg) tripped us. Funding
   converts correct reads into actual P&L.
3. **Whole-share + resting broker stops** (unlocked by size) retire the fractional MANUAL-stop babysitting
   and close the cadence/execution gap that cost us NVDA 9/17 & META 9/21. This is arguably a bigger edge
   than the extra buying power itself.
DISCIPLINE HELD on a charged day: refused a forced end-of-day "celebration" trade on a flat/choppy tape.
The rule for the funded era is unchanged in spirit — bigger size, SAME % risk framework; defined-risk +
resting stops; take clean setups, never force. "Get this bread but ideally don't lose" = positive
expectancy over many small controlled bets, not one hero swing. Still 3/20 to the Phase-2 (shorting) gate;
puts are the sanctioned defined-risk downside meanwhile. First real deployment on the scaled toolkit: Fri.

## Session lesson — 2026-09-25 (Fri, 0 trades; FIRST day on the scaled/funded toolkit, E~$500)
First live day with the funded account + full toolkit (whole-share+resting stops, affordable options,
swing). Result: no-trade — and the lesson is about WHY, honestly:
1. **Funding fixed SIZE, not SETUP AVAILABILITY.** We can finally afford real options and whole-share
   positions with resting stops, but a choppy green-ish day with uncooperative leaders still produced
   zero clean pullback-reclaims. More capital doesn't manufacture a clean pitch — the tape still has to
   give one. Expect no-trade days to persist; they're now "waiting for quality," not "can't afford it."
2. **Held the post-funding discipline.** The classic mistake is forcing a trade on day 1 to "use" the
   new money; refused it (green index tape but no liquid RS-leader setup). PDT 0/3 preserved for real
   setups. This is exactly the counterweight role — bigger tools must not loosen the trigger.
3. **Vehicle-by-price tiering (new, practical):** at $500, whole-share + resting stop fits names <=~$250
   (NVDA/ORCL tier); pricier leaders (AMD ~$630, META ~$750) route to options (~$50 cap) or fractional.
   So the toolkit auto-selects the instrument by underlying price.
4. **META watch:** rifled +4.3% Thu then bled ~-3.3% Fri — a big two-day round trip. No clean put
   trigger intraday (steady grind, not a failed-bounce), consistent with the "don't chase the knife"
   rule. If it keeps rolling, a failed-bounce-below-VWAP put is the setup, not chasing the drop.
NET: capital protected at $500.26; the machine is armed and correct; we just need the tape to hand us a
   clean setup. Same patience, bigger dollars when it comes. 3/20 to Phase-2; expectancy + (n=3).
