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
| 2026-12-09 (close) | ~$10,039.86 | ~+$21.36 (AAPL+META SIM shorts, stock-leg) | ~+0.40% |
| 2026-12-10 (close) | ~$10,128.99 | ~+$89.13 (AAPL+MSFT SIM shorts, stock-leg) | ~+1.29% |
| 2026-12-11 (close) | ~$10,085.79 | ~−$43.20 (MSFT+AMZN longs, LOSS) | ~+0.86% |
| 2026-12-14 (close) | ~$10,131.36 | ~+$45.57 (MSFT+AAPL SIM shorts) | ~+1.31% |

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

### 2026-12-09 (Wed) — $10k engine: 2 paper SIM-ONLY shorts (AAPL, META), +$21.36 stock-leg | live $500: 0 trades
Failed-green / distribution day: strong green open that lost VWAP by ~11:51 ET and broke down into the close. Ran today's 30-min leader data through the harness trigger logic (`sim_10k/backtest.py`: `session_vwap` + `long_triggers`/`short_triggers`), session VWAP from the 30-min bars. Prior closes (12/08 official) supplied for the non-extended / A+ checks.
- **Regime:** of the 12 coincident 30-min bars, **1 long / 8 short / 3 mixed** (SPY & QQQ both < their session VWAP from the 2nd bar onward). `day_long = 1 < 3` → **LONGS DISABLED**; `day_short = 8 ≥ 3` → short side active. Correct for a risk-off fade.
- **Triggers:** 7 leaders fired a clean bounce-to-VWAP-fail short (AAPL, META, AMZN, GOOGL, UBER @ idx4; NVDA idx6; AMD idx9) — all RR 2.0, none A+ (no single leader was both ≥1.5% red *and* tight to VWAP at the entry bar). Engine took the **top 2 uncapped** (no-PDT, max 2/day; all tied on quality → first two chronologically/stably ranked):
  - **AAPL SHORT (SIM-ONLY) 7 sh @ ~350.94**, stop ~352.91, target ~347.01 (RR 2.0). Rolled over off the VWAP retest, +1.10R, held to the close exit → **+$15.18** stock-leg.
  - **META SHORT (SIM-ONLY) 3 sh @ ~645.50**, stop ~655.05, target ~626.38 (RR 2.0). +0.22R, held to the close exit → **+$6.19** stock-leg.
  - **Sizing @ ~$10,018:** 0.75% risk (~$75) each; share counts notional/risk-capped (META's ~$9.55 stop distance caps it to 3 sh).
- **STOCK-LEG day P&L: +$21.36.** Put-equivalent estimates came out **negative** (AAPL −$36, META −$143) under the harness's crude premium (3.5% spot) / theta (−10%) / 0.40-delta model — the move/delta didn't cover the modeled premium+theta over a half-day hold. Flagged **ESTIMATE-ONLY, not counted** in the equity (the option-premium model is the known-unreliable part of the harness; stock-leg P&L is the clean figure).
- **Legal vs sim:** **both legs are SHORT = SIM-ONLY (Phase-2, gated OFF live).** The live $500 account ran **zero** trades (equity shorting not permitted, and no clean affordable long/put presented) — which was correct. The paper engine's +$21.36 came **entirely** from the short side the live account cannot touch.
- **KEY LESSON (day 3):** unlike 12/08 (where the edge was *leader selection*, a live-legal long), today's entire paper edge is the **SIM-ONLY short side**. On a risk-off fade the live long-only/$500 engine has no legal expression, so its flat day and the paper engine's gain are *both* right — the gap is precisely the **Phase-2 short-side capability** the live account doesn't have yet. This is the cleanest data point so far for "what shorting would add," and also the honest caveat: that upside is unavailable live until Phase-2 opens.
- **Caveats:** 30-min resolution (not tick-faithful); SIM-ONLY shorts are not live-legal; option legs estimate-only and here *negative*; 5bps slippage modeled, nothing further; session VWAP from 30-min typical price.

Running paper P&L: **+$39.86 / +0.40%** over 3 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM shorts). Live $500 engine over the same 3 days: 0 trades, $0. Note: **all of the paper track's gains so far split as $18.50 live-legal (long) + $21.36 SIM-only (short)** — roughly half the paper edge to date is not available to the live account until Phase-2.

### 2026-12-10 (Thu) — $10k engine: 2 paper SIM-ONLY shorts (AAPL, MSFT), +$89.13 stock-leg | live $500: 0 trades
Broad risk-off ~−2.7% down day: mild-red open → brief divergent tech bounce that failed within the hour → clean one-way grind to the close. Ran today's 30-min leader data through the harness trigger logic (`sim_10k/backtest.py`: `session_vwap` + `long_triggers`/`short_triggers`); prior closes = 12/09 official.
- **Regime:** of the 12 coincident 30-min bars, **1 long / 11 short / 0 mixed** — only the opening bar was green; SPY & QQQ were both <VWAP from the 2nd bar straight to the close. `day_long = 1 < 3` → **LONGS DISABLED**; `day_short = 11` → short side active. The cleanest, most sustained risk-off read of the track so far.
- **Triggers:** 5 leaders fired a bounce-to-VWAP-fail short at idx2 (the ~10:30 ET bar, after the early green failed): AAPL, MSFT, AMZN, GOOGL, UBER — all RR 2.0; **AAPL flagged A+** (≥1.5% red from prior close *and* tight to VWAP at entry). Engine took the **top 2 uncapped** (no-PDT, max 2/day, A+ ranked first):
  - **AAPL SHORT (SIM-ONLY) 11 sh @ ~346.65** (A+ → 1.5% risk ~$150), stop ~351.33, target ~337.29 (RR 2.0). Rolled over, +1.02R, held to the close exit → **+$52.67** stock-leg.
  - **MSFT SHORT (SIM-ONLY) 5 sh @ ~451.49**, stop ~459.22, +0.94R, trail exit → **+$36.47** stock-leg.
- **STOCK-LEG day P&L: +$89.13** (largest of the track). Put-equivalent estimates came out **positive** today (AAPL ≈ +$70, MSFT ≈ +$134) — the −2.7% move was large enough for the modeled delta gain to clear the premium+theta, the opposite of 12/09's smaller move. Still flagged **ESTIMATE-ONLY, not counted** in the equity (stock-leg is the clean figure).
- **Legal vs sim:** **both legs are SHORT = SIM-ONLY (Phase-2, gated OFF live).** The live $500 account ran **zero** trades (shorting not permitted; no clean affordable long/put) — correct. The paper engine's +$89.13 is entirely the short side the live account can't touch.
- **KEY LESSON (day 4):** this is the **biggest live-vs-paper gap of the track** (+$89 paper vs $0 live), and it is *entirely* the gated short side. A strong, sustained broad risk-off day is simultaneously the **best regime for the (unavailable) Phase-2 short side and the worst for the live long-only/$500 engine** — which is why the live flat day and the paper gain are both the right call. The track is now cleanly showing *where* the capital/Phase-2 value concentrates: risk-off days.
- **Caveats:** 30-min resolution (not tick-faithful); SIM-ONLY shorts not live-legal; option legs estimate-only; 5bps slippage only; session VWAP from 30-min typical price.

Running paper P&L: **+$128.99 / +1.29%** over 4 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM shorts, 12/10 +$89.13 SIM shorts). Live $500 engine over the same 4 days: 0 trades, $0. **Split to date: ~$18.50 live-legal (long) + ~$110.49 SIM-only (short)** — the majority (~86%) of the paper edge is the gated Phase-2 short side, concentrated on the two risk-off days.

### 2026-12-11 (Fri) — $10k engine: 2 paper longs (MSFT, AMZN), −$43.20 LOSS | live $500: 0 trades  [backfilled Mon 12/14]
Tech-led green recovery day (QQQ closed +1.26%) after Thu's −2.9%. Broad VWAP reclaim ~10:50 ET, then a steady one-way grind up with no clean pullback until too late. Ran Fri's 30-min leader bars through the harness (`session_vwap` + `long_triggers`/`short_triggers`); prevcloses = Thu 12/10 official.
- **Regime:** of 13 coincident 30-min bars, **9 long / 2 short / 2 mixed** → `day_long = 9 ≥ 3` → **LONG side active**, shorts off. A clean green-trend regime.
- **Triggers:** 7 leaders fired a pullback-to-rising-VWAP long (MSFT, AMZN, GOOGL, PLTR @ idx2; NVDA idx3; AAPL, UBER idx6) — all RR 2.0, none A+. Engine took the **top 2 chronological** (idx2, uncapped 2/day): MSFT and AMZN.
  - **MSFT long 5 sh @ ~442.30**, stop ~436.99, target ~452.92 (RR 2.0). Never hit +1R; faded and closed below entry → −0.46R → **−$12.21**.
  - **AMZN long 9 sh @ ~255.66**, stop ~250.47, target ~266.04 (RR 2.0). Faded harder, close exit → −0.66R → **−$30.98**.
- **STOCK-LEG day P&L: −$43.20** (first losing paper day). Both are **LONG = live-legal** expressions.
- **KEY HONEST LESSON (day 5):** the paper engine is **not** a money machine. Its mechanical idx2 long entries bought the *early pop* on MSFT/AMZN, which chopped and faded, and it **missed the day's actual leaders** (META closed +5.8%, NVDA/AMD recovered hard) because it takes the first chronological triggers, not the strongest names. The live account's no-trade Friday **dodged** this −$43 loss. This tempers the live-vs-paper "gap": the long side is noisy and can lose; the measured edge so far sits in the (gated) short side on risk-off days.
- **Caveats:** 30-min resolution; close-exit modeling; 5bps slippage only; the harness's leader-selection is chronological, not strength-ranked (a known limitation).

Running paper P&L: **+$85.79 / +0.86%** over 5 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM short, 12/10 +$89.13 SIM short, 12/11 −$43.20 long). Live $500 engine over the same week: 0 trades, $0. **Split: live-legal LONG legs net ~−$24.70; SIM-only SHORT legs net +$110.49.** The entire positive edge to date is the gated short side on the two risk-off days; the live-legal long side is a net loser over the sample. (≈ +0.17%/day, not 1%/day — see the 12/11 weekly review in trade_ledger.md.)

### 2026-12-14 (Mon) — $10k engine: 2 paper SIM-ONLY shorts (MSFT, AAPL), +$45.57 | live $500: 0 trades
Bull-trap/failed-rally day: broad green open (QQQ +1.39% at 09:51) fully reversed to a red close near the lows (SPY −0.75%, QQQ −0.84%). Ran today's 30-min leaders through the harness; prevcloses = Fri 12/11 official.
- **Regime:** 13 coincident 30-min bars = **2 long / 11 short / 0 mixed**. The green open produced only the first 2 bars as long — **below the `day_long ≥ 3` gate**, so the harness **correctly did NOT take a long** (it avoided the bull-trap that a naive long-chaser, or the live armed-long, would have been tempted by). `day_short = 11` → short side active once the reversal set in.
- **Triggers:** 8 leaders fired a bounce-to-VWAP-fail short (MSFT, AAPL, META @ idx2 as the early reversal hit; NVDA/AMZN/GOOGL/PLTR/UBER @ idx4). All RR 2.0, none A+. Engine took the **top 2** (MSFT, AAPL):
  - **MSFT SHORT 5 sh @ ~436.99**, +1.02R, trail exit → **+$21.59**
  - **AAPL SHORT 7 sh @ ~336.94**, +0.97R, trail exit → **+$23.99**
- **STOCK-LEG day P&L: +$45.57.** Both **SHORT = SIM-ONLY (Phase-2, gated OFF live).** The live account ran zero trades (long-only; the armed long correctly declined) — so the paper short gain is again the gated side.
- **KEY (day 6):** the harness's `day_long ≥ 3` regime gate did its job — it sat out the bull-trap long (the same trap the live engine declined by hand) and only engaged the short side after the reversal confirmed. Reinforces that the measured edge is the short side on failed-rally / risk-off days, and that the long side's regime gate is protective, not additive, on a reversal day.
- **Caveats:** 30-min resolution; SIM-only shorts not live-legal; option legs estimate-only (positive today, +$19 each); chronological (not strength-ranked) leader selection.

Running paper P&L: **+$131.36 / +1.31%** over 6 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM short, 12/10 +$89.13 SIM short, 12/11 −$43.20 long, 12/14 +$45.57 SIM short). Live $500 engine over the same 6 days: 0 trades, $0. **Split: live-legal LONG legs net ~−$24.70; SIM-only SHORT legs net ~+$156.05.** Every dollar of positive edge is the gated Phase-2 short side; the live-legal long side remains a net loser over the sample.

### 2026-12-15 (Tue) — $10k engine: 2 paper SIM-ONLY shorts (NVDA A+, MSFT), +$43.53 | live $500: 0 trades
Third straight failed-green/bull-trap day: pre-market gap-up (SPY +0.68%/QQQ +0.89%) reversed from the open and ground to a broad red close near lows (SPY −0.74%, QQQ −0.12%, IWM −1.31%, UBER −4.1%, NVDA −2.8%). Ran Tue's 30-min leader bars through the harness (`session_vwap` + `long_triggers`/`short_triggers`); prevcloses = Mon 12/14 official.
- **Regime:** of 13 coincident 30-min bars, **0 long / 11 short / 2 mixed** → `day_long = 0 < 3` → **LONGS DISABLED** (the gap-up produced zero green-confirm bars — SPY+QQQ were never coincident >VWAP; the open bar already closed <VWAP). `day_short = 11` → short side active. The cleanest no-long read of the forward track.
- **Triggers:** 7 leaders fired a bounce-to-VWAP-fail short — MSFT, AAPL, GOOGL @ idx2 (the early reversal); AMZN @ idx5; NVDA, META @ idx6; PLTR @ idx11. All RR 2.0; **NVDA flagged A+** (≥1.5% red from prior close *and* tight to VWAP at entry). Engine took the **top 2** (A+ ranked first):
  - **NVDA SHORT (SIM-ONLY) 33 sh @ ~120.70** (A+ → 1.5% risk ~$152), stop ~122.26, target ~117.59 (RR 2.0). Ground sideways after entry, didn't reach 2R; close exit +0.38R → **+$19.62** stock-leg.
  - **MSFT SHORT (SIM-ONLY) 5 sh @ ~427.13**, stop ~432.62, +0.87R, trail exit → **+$23.91** stock-leg.
- **STOCK-LEG day P&L: +$43.53.** Put-equiv estimates mixed (NVDA ≈ −$18 — its small +0.38R move didn't clear premium+theta; MSFT ≈ +$42). **ESTIMATE-ONLY, not counted** (stock-leg is the clean figure).
- **Legal vs sim:** **both legs are SHORT = SIM-ONLY (Phase-2, gated OFF live).** The live $500 account ran **zero** trades (shorting not permitted; no clean affordable put — index puts priced out at the $100 cap, UBER/NVDA extended mid-breakdown all day with no bounce-to-VWAP-fail to enter) — correct. The paper engine's +$43.53 is again entirely the short side the live account can't touch.
- **KEY (day 7):** the 1st full session under the now-LIVE put-side rule, and it illustrated the rule's own caveat perfectly: a confirmed broad risk-off (exactly the regime the rule arms puts for) that nonetheless gave the live $500 engine **no boardable put** — a one-way slide from the open (no clean bounce-to-VWAP-fail entry) plus index puts priced out. The harness's SIM short caught the move the live account structurally cannot. Reinforces that activating the put side is a *partial* unlock; cap/capital/Phase-2 remain the real levers.
- **Caveats:** 30-min resolution; SIM-only shorts not live-legal; option legs estimate-only; 5bps slippage only; chronological (not strength-ranked) leader selection.

Running paper P&L: **+$174.89 / +1.75%** over 7 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM short, 12/10 +$89.13 SIM short, 12/11 −$43.20 long, 12/14 +$45.57 SIM short, 12/15 +$43.53 SIM short). Live $500 engine over the same 7 days: 0 trades, $0. **Split: live-legal LONG legs net ~−$24.70; SIM-only SHORT legs net ~+$199.58.** Every dollar of positive edge remains the gated Phase-2 short side; the live-legal long side is still a net loser over the sample. (≈ +0.25%/day, not 1%/day.)

### 2026-12-16 (Wed) — $10k engine: 2 paper SIM-ONLY shorts (NVDA, AMD) BOTH STOPPED, −$106.81 LOSS | live $500: 0 trades
Whippy reversal-UP day: 4th straight gap-up, faded early (red open bars) THEN reversed into a sustained broad green grind-higher that held into the close (SPY +1.27%, QQQ +2.27%, IWM +0.97%; semis led — NVDA +3.5%, AMD +10%, META +3.2%). Ran Wed's 30-min leaders through the harness; prevcloses = Tue 12/15 official.
- **Regime:** of 13 coincident 30-min bars, **9 long / 3 short / 1 mixed**. The early fade printed short bars at idx0/2/3, THEN the reversal flipped it to long bars idx4-12. `day_long=9≥3` AND `day_short=3≥3` → **BOTH sides active** (the first both-active regime of the track — a classic whipsaw signature).
- **Triggers:** 9 symbols fired — 3 early shorts (NVDA idx2, AMD idx3, PLTR idx3) + 6 later longs (MSFT/GOOGL/UBER idx4, AAPL/AMZN idx6, META idx8). All RR 2.0, none A+. The engine ranks by (A+, RR) then idx, so with no A+ and all RR 2.0 it took the **two earliest-idx triggers = NVDA short (idx2) + AMD short (idx3)** — the morning-dip shorts, placed right before the all-day reversal up.
  - **NVDA SHORT (SIM-ONLY) 21 sh @ ~119.64**, stop ~122.14 → STOPPED as NVDA rallied to 123.46 → **−1.00R → −$52.52**.
  - **AMD SHORT (SIM-ONLY) 5 sh @ ~433.15**, stop ~444.01 → STOPPED as AMD ripped to ~457 (+10% day) → **−1.00R → −$54.29**.
- **STOCK-LEG day P&L: −$106.81** (largest losing day of the track). Both SHORT = SIM-ONLY.
- **KEY HONEST LESSON (day 8):** this is the **most important corrective to the "the edge is the gated short side" narrative**. On a whippy REVERSAL-UP day the mechanical early-trigger harness SHORTED the morning dip (idx2/3) right before the market reversed up all day, and both shorts stopped out — while the 6 LATER LONG triggers (idx4-8, incl. META/AMD that ran hard) would have WON but were never reached (2/day cap, early-idx priority). Same mechanical flaw that lost on 12/11 (took early-pop longs, missed the real leaders), now on the short side. The short side is **NOT** a one-way money machine; it gets whipsawed on reversal days exactly like the long side does. The live $500 account's disciplined no-trade **DODGED this −$107 paper loss** (2nd time — cf 12/11), because the day never gave a clean non-extended entry on an affordable name.
- **Caveats:** 30-min resolution; SIM-only shorts not live-legal; **chronological (not strength-ranked) leader selection is now shown to actively HURT on both-active/reversal days** — a real harness limitation, not just a footnote; option legs estimate-only (both deeply negative on the stopped shorts).

Running paper P&L: **+$68.08 / +0.68%** over 8 sessions (12/07 flat, 12/08 +$18.50 long, 12/09 +$21.36 SIM short, 12/10 +$89.13 SIM short, 12/11 −$43.20 long, 12/14 +$45.57 SIM short, 12/15 +$43.53 SIM short, 12/16 −$106.81 SIM short). Live $500 engine over the same 8 days: 0 trades, $0. **Split: live-legal LONG legs net ~−$24.70; SIM-only SHORT legs net ~+$92.77** (down from +$199.58 — one reversal day gave back more than half the short-side "edge"). The honest read after 8 sessions: the paper engine is **+0.68% total (~+0.09%/day), noisy, and whipsaws on reversal days on BOTH sides** — nowhere near 1%/day, and the short-side advantage is far thinner and less reliable than the first few risk-off days suggested. The live account's flat record has now dodged the two worst paper days (12/11 −$43, 12/16 −$107).

### 2026-12-17 (Thu) — $10k engine: 2 paper LIVE-LEGAL longs (MSFT, AMZN), +$26.04 | live $500: 0 trades
Monster broad RISK-ON day: strong continuation gap-up (3rd up-day) that held + extended all session to a strong green close. SPY +3.08%, QQQ +4.11%, IWM +2.33%; AI/semis ripped — NVDA +11.6%, AMD +10.3%, PLTR +6.8%, GOOGL +5.2%, MSFT +4.1%, META +3.8%, AMZN +3.7%; AAPL +0.72% laggard. Ran Thu's 30-min leaders through the harness; prevcloses = Wed 12/16 official.
- **Regime:** 13 of 13 coincident 30-min bars **long** (0 short / 0 mixed) — a perfect one-way uptrend, the cleanest day_long of the track. `day_long=13` → long side fully active.
- **Triggers — only 3 of 9 leaders fired, and the KEY finding is WHICH:** the long-trigger's `(price/prevclose-1) > 0.04` extension cap **SKIPPED every one of the day's biggest winners** — NVDA (+11.6%), AMD (+10.3%), META, PLTR, GOOGL, and even QQQ were all >4% above prior close from the open, so NO long trigger fired on them. Only the modest-gap names qualified: MSFT (ext +3.8%), AMZN (+3.3%), AAPL (+0.4%). Engine took top-2 (A+ first): 
  - **MSFT long 9 sh @ ~438.38** (A+), stop ~434.47 → ground up but never hit the +2R target; close exit +0.34R → **+$11.80**.
  - **AMZN long 15 sh @ ~258.75** (A+), stop ~257.30 → +0.66R, trail exit → **+$14.24**.
- **STOCK-LEG day P&L: +$26.04.** Both LONG = **live-legal** expressions (fractional-affordable). 
- **KEY LESSON (day 9):** on the single biggest up-day of the stretch (+3-4% broad, +10% semis), the harness captured only **+$26** — because (1) its 4% gap cap structurally EXCLUDED the day's monster leaders (NVDA/AMD/META/PLTR), leaving the real trends entirely on the table, and (2) the mechanical close/trail exits clipped the modest names it did take at +0.34R/+0.66R, well short of the 2R targets. The live $500 account was flat (no clean non-extended pullback entry presented all day — the same grind-up miss). So on a monster green day BOTH engines badly underperformed the tape: live $0, paper +$26, market +3-4%. The 4% cap is partly protective (dodges gap-and-crap) but also means this strategy never rides the biggest directional days. This is a core honest limitation for the feasibility picture.
- **Caveats:** 30-min resolution; the 4% extension cap excludes big gappers (shown today to leave the biggest winners untaken); chronological leader selection; close/trail exits clip trends; no shorts today.

Running paper P&L: **+$94.12 / +0.94%** over 9 sessions (12/07 flat, 12/08 +$18.50, 12/09 +$21.36, 12/10 +$89.13, 12/11 −$43.20, 12/14 +$45.57, 12/15 +$43.53, 12/16 −$106.81, 12/17 +$26.04). Live $500 engine over the same 9 days: 0 trades, $0. **Split: live-legal LONG legs net ~+$1.34 (back to ~breakeven after today's +$26); SIM-only SHORT legs net ~+$92.77.** Honest 9-session read: **+0.94% total (~+0.10%/day), NOT 1%/day; the long side is a coin-flip around breakeven, the short side carried the whole number and gave half of it back on one reversal day (12/16). The engine systematically fails to capture big directional days (the 4% cap + mechanical exits). The live flat record has dodged the 2 worst paper days and missed the 2 best up-days — net, being flat has cost little and saved a lot of variance.**

### 2026-12-18 (Fri, opex) — $10k engine: 2 paper LIVE-LEGAL longs (META, NVDA), +$27.83 | live $500: 0 trades
Buyable-dip-that-reclaimed day: modest gap-DOWN open (SPY −0.31%/QQQ −0.37% off Thu official) bought in the first 20min, reclaimed VWAP green, ground higher all session to a broad green close near highs. SPY +1.06%, QQQ +1.36%, IWM +0.85%, UBER +1.70%; leaders MSFT +3.07%, AAPL +2.56%, PLTR +4.51%, AMZN +2.09%, NVDA +1.60% (semis cooled after Thu's monster +10-11%), META +1.33%, GOOGL +1.04%, AMD +0.82%. Ran Fri's 30-min leaders through the harness; prevcloses = Thu 12/17 official.
- **Regime:** 12 of 13 coincident 30-min bars **long** (0 short / 1 mixed — only the open bar, during the gap-down dip, was mixed; it flipped long from bar 1 on the reclaim). `day_long=12` → long side fully active.
- **Triggers — 6 leaders fired (META, NVDA, MSFT, AAPL, GOOGL, UBER), all RR 2.0, META the only A+.** Engine ranks (A+, RR) then idx → took META (A+, idx5) + NVDA (idx2):
  - **META long 5 sh @ ~714.91** (A+, ext +1.5%), stop ~711.36 → chopped sideways, never cleared +2R, closed slightly <VWAP → −0.45R close exit → **−$8.06**.
  - **NVDA long 18 sh @ ~136.76** (ext −0.8%, i.e. NVDA opened red/flat and reclaimed), stop ~134.73 → +0.98R, trail exit → **+$35.89**.
- **STOCK-LEG day P&L: +$27.83.** Both LONG = **live-legal** fractional-affordable expressions.
- **KEY LESSON (day 10):** same under-capture pattern as 12/17 — on a clean broad up-day the harness caught only **+$28** of it. The day's biggest movers (PLTR +4.5%, MSFT +3.1%, AAPL +2.6%) were either ranked out of the chronological top-2 or clipped by mechanical close/trail exits; the A+ pick (META) actually **lost** (sideways chop below VWAP while the tape rose). NVDA, which opened red and reclaimed (low extension, early idx2 trigger), carried the day. Reinforces: the engine does not ride trends — it nibbles them. Live $500 was flat: the week's first clean non-extended live-legal long trigger (10:10 QQQ tag-and-turn) fired but the ~12-min attended-wake cadence missed the single-bar entry → **execution cadence, not just capital, is now a documented live constraint.**
- **Caveats:** 30-min resolution; SIM none today (both legs long = live-legal); chronological (not strength-ranked) top-2 selection; the A+ flag mis-ranked the loser first today; close/trail exits clip trends; 5bps slippage.

Running paper P&L: **+$121.95 / +1.22%** over 10 sessions (12/07 flat, 12/08 +$18.50, 12/09 +$21.36, 12/10 +$89.13, 12/11 −$43.20, 12/14 +$45.57, 12/15 +$43.53, 12/16 −$106.81, 12/17 +$26.04, 12/18 +$27.83). Live $500 engine over the same 10 days: 0 trades, $0. **Split: live-legal LONG legs net ~+$29.17 (two clean up-days 12/17-18 lifted it off breakeven); SIM-only SHORT legs net ~+$92.77.** Honest 10-session read: **+1.22% total (~+0.12%/day), NOT 1%/day.** The long side is a coin-flip that turns modestly positive only on clean up-days; the short side carried ~76% of the number and gave half of it back on one reversal day (12/16); the engine systematically **under-captures big directional days** (4% cap + mechanical exits — 12/17 caught +$26 of a +3-4% day, 12/18 +$28 of a broad green day) **and whipsaws reversal days** (12/16 −$107). The live flat record has dodged the 2 worst paper days and missed the 2 best up-days — net low cost, far lower variance. **WEEK 12/14-12/18 paper Δ ~+$36.16; 5 straight no-trade live days. The binding live constraint remains instrument/capital (and now execution cadence) — the real levers are cap size / capital / Phase-2 shorting (~76% of the paper edge, still gated OFF live), not watching harder.**
