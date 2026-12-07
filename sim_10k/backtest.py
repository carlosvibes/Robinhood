#!/usr/bin/env python3
"""
$10,000 account backtest harness  (SIM-ONLY — does not touch the live account).

Reads cached Robinhood OHLCV JSON (daily + 30-minute) and replays the
robinhood-day-trader engine at $10k sizing over ~3 months (2026-09-08 -> 2026-12-04).

Models:
  LONG  : coincident SPY&QQQ > session VWAP; a non-extended leader pulls back to
          rising VWAP and holds, then turns up -> enter; scale half at +1R, trail rest.
  SHORT : coincident SPY&QQQ < session VWAP (risk-off), a non-extended-DOWN name
          bounces to VWAP and FAILS -> short underlying; scale half at +1R, trail.
          (Phase-2 SIM-ONLY. Put-equivalent P&L also estimated.)
Rails : RR>=1.5 hard, risk 0.75% (B) / 1.5% (A+), notional cap 25%/40%, reserve 25%,
        flat by close (intraday day-trades), slippage 5bps.
PDT   : harness computes both scenarios. NOTE the federal $25k PDT rule was ELIMINATED 2026-06-04,
        so the pdt_on=False (uncapped) run is the realistic headline; pdt_on=True kept as reference.

Caveats (see RULESET_10K.md §5): discretionary rules codified mechanically; 30-min
resolution not tick-faithful; VWAP computed from 30-min typical price; options estimated.
"""
import json, math, statistics
from pathlib import Path
from datetime import datetime, timedelta

DATADIR = Path("/tmp/claude-0/-home-user-Robinhood/3a63af6b-cab0-5b47-9cd5-4183874640be/scratchpad/sim_data")
OUTDIR  = Path("/home/user/Robinhood/sim_10k")

START_EQUITY   = 10_000.0
RISK_B         = 0.0075      # 0.75% standard
RISK_A         = 0.015       # 1.5% A+
MAXNOTION_B    = 0.25
MAXNOTION_A    = 0.40
RESERVE_FRAC   = 0.25
RR_MIN         = 1.5
SCALE_R        = 1.0         # sell half at +1R
SLIP           = 0.0005      # 5 bps each side
PDT_LIMIT      = 3           # per rolling 5 trading days
LEADERS = ["NVDA","MSFT","AAPL","META","AMZN","GOOGL","AVGO","TSLA","AMD","PLTR",
           "JPM","XOM","UNH","COST","WMT","LLY","V","UBER"]
REGIME  = ["SPY","QQQ"]
PUT_DELTA = 0.40            # assumed put delta for option-equiv estimate
PUT_PREM_FRAC = 0.035       # assumed put premium ~3.5% of spot (2-wk, near-money)

def load(fn):
    return json.loads((DATADIR/fn).read_text())

def f(x):
    try: return float(x)
    except: return None

def by_symbol(blob):
    out = {}
    for r in blob["data"]["results"]:
        out[r["symbol"]] = r["bars"]
    return out

def day_of(ts):   # '2026-09-08T13:30:00Z' -> '2026-09-08'
    return ts[:10]

def session_vwap(bars):
    """Return list of (bar, vwap, day) with cumulative session VWAP reset each day."""
    out, cur_day, cum_pv, cum_v = [], None, 0.0, 0.0
    for b in bars:
        d = day_of(b["begins_at"])
        if d != cur_day:
            cur_day, cum_pv, cum_v = d, 0.0, 0.0
        h,l,c,v = f(b["high_price"]),f(b["low_price"]),f(b["close_price"]),float(b["volume"] or 0)
        tp = (h+l+c)/3.0
        cum_pv += tp*v; cum_v += v
        vwap = cum_pv/cum_v if cum_v>0 else c
        out.append({"ts":b["begins_at"],"day":d,"o":f(b["open_price"]),"h":h,"l":l,"c":c,"v":v,"vwap":vwap})
    return out

# ---------- load ----------
daily = by_symbol(load("daily.json"))
intr  = by_symbol(load("intraday30.json"))

# prior-day close per symbol per day (for day-change / non-extended checks)
prevclose = {}
for sym,bars in daily.items():
    pc = {}
    prev = None
    for b in bars:
        d = day_of(b["begins_at"])
        pc[d] = prev            # prior session close as of this day
        prev = f(b["close_price"])
    prevclose[sym] = pc

# intraday indexed by symbol -> day -> [bars]
vw = {sym: session_vwap(bars) for sym,bars in intr.items()}
days_all = sorted({x["day"] for x in vw["SPY"]})
def day_bars(sym, d): return [x for x in vw[sym] if x["day"]==d]

# ---------- regime per (day, bar-index) ----------
def regime_series(d):
    """Return list over bar index: 'long' if SPY&QQQ>VWAP, 'short' if both<VWAP, else 'mixed'."""
    spy, qqq = day_bars("SPY",d), day_bars("QQQ",d)
    n = min(len(spy),len(qqq))
    reg=[]
    for i in range(n):
        s_up = spy[i]["c"] > spy[i]["vwap"]
        q_up = qqq[i]["c"] > qqq[i]["vwap"]
        s_dn = spy[i]["c"] < spy[i]["vwap"]
        q_dn = qqq[i]["c"] < qqq[i]["vwap"]
        reg.append("long" if (s_up and q_up) else "short" if (s_dn and q_dn) else "mixed")
    return reg

# ---------- trigger detection ----------
def long_triggers(sym, d, reg):
    """Yield dicts for a pullback-to-rising-VWAP-that-holds long entry."""
    b = day_bars(sym,d)
    pc = prevclose[sym].get(d)
    if pc is None or len(b)<4: return []
    out=[]
    for i in range(2,len(b)-1):
        if i>=len(reg) or reg[i]!="long":      # need coincident confirm at entry bar
            continue
        price=b[i]["c"]; vwap=b[i]["vwap"]
        # leader relative strength + non-extended
        if price <= vwap:                       # must be above its own VWAP
            continue
        if (price/pc-1) > 0.04:                 # already up >4% = extended/parabolic
            continue
        if (price/vwap-1) > 0.015:              # stretched >1.5% above VWAP = not a pullback entry
            continue
        vwap_rising = b[i]["vwap"] > b[i-2]["vwap"]
        if not vwap_rising:
            continue
        # pullback bar = prior bar tagged near rising VWAP (low within 0.3%)
        pb = b[i-1]
        tagged = pb["l"] <= pb["vwap"]*1.003 and pb["l"] >= pb["vwap"]*0.985
        turn_up = b[i]["c"] > pb["h"]           # confirming turn-up closes above pullback bar high
        if not (tagged and turn_up):
            continue
        entry = price*(1+SLIP)
        stop  = min(pb["l"], b[i]["vwap"])*(1-SLIP)
        rps   = entry-stop
        if rps<=0: continue
        target= entry + 2.0*rps                 # 2R objective; scale half at 1R
        rr    = (target-entry)/rps
        if rr < RR_MIN: continue
        # A+ if strong coincident trend + clear leadership
        aplus = (b[i]["c"]/pc-1) >= 0.015 and (price/vwap-1) <= 0.008
        out.append(dict(sym=sym,day=d,idx=i,side="long",entry=entry,stop=stop,
                        target=target,rps=rps,rr=rr,aplus=aplus))
    return out

def short_triggers(sym, d, reg):
    """Yield dicts for a bounce-to-VWAP-that-fails short entry (risk-off)."""
    b = day_bars(sym,d)
    pc = prevclose[sym].get(d)
    if pc is None or len(b)<4: return []
    out=[]
    for i in range(2,len(b)-1):
        if i>=len(reg) or reg[i]!="short":
            continue
        price=b[i]["c"]; vwap=b[i]["vwap"]
        if price >= vwap:                       # must be below its own VWAP
            continue
        if (price/pc-1) < -0.03:                # already crashed >3% = extended-down, no chase
            continue
        if (vwap/price-1) > 0.015:              # too far below VWAP = not a bounce-fail entry
            continue
        vwap_falling = b[i]["vwap"] < b[i-2]["vwap"]
        if not vwap_falling:
            continue
        pb = b[i-1]                              # bounce bar tagged near falling VWAP from below
        tagged = pb["h"] >= pb["vwap"]*0.997 and pb["h"] <= pb["vwap"]*1.015
        roll_over = b[i]["c"] < pb["l"]
        if not (tagged and roll_over):
            continue
        entry = price*(1-SLIP)
        stop  = max(pb["h"], b[i]["vwap"])*(1+SLIP)
        rps   = stop-entry
        if rps<=0: continue
        target= entry - 2.0*rps
        rr    = (entry-target)/rps
        if rr < RR_MIN: continue
        aplus = (b[i]["c"]/pc-1) <= -0.015 and (vwap/price-1) <= 0.008
        out.append(dict(sym=sym,day=d,idx=i,side="short",entry=entry,stop=stop,
                        target=target,rps=rps,rr=rr,aplus=aplus))
    return out

# ---------- simulate one trade forward (scale half at 1R, trail rest, flat by close) ----------
def simulate(tr):
    b = day_bars(tr["sym"],tr["day"])
    i0=tr["idx"]; side=tr["side"]; entry=tr["entry"]; stop=tr["stop"]; rps=tr["rps"]
    t1 = entry + (1.0*rps if side=="long" else -1.0*rps)   # scale-half level (+1R)
    half_done=False; exit_px=None; exit_reason=None; realized_R=0.0
    cur_stop=stop
    for j in range(i0+1, len(b)):
        bar=b[j]
        if side=="long":
            # stop first (conservative)
            if bar["l"]<=cur_stop:
                exit_px=cur_stop; exit_reason="stop" if not half_done else "trail";
                realized_R += (0.5 if half_done else 1.0)*((cur_stop-entry)/rps)
                break
            if not half_done and bar["h"]>=t1:
                realized_R += 0.5*1.0            # +1R on half
                half_done=True; cur_stop=entry   # move to breakeven
            # VWAP stop: close below VWAP exits remainder
            if half_done and bar["c"]<bar["vwap"]:
                exit_px=bar["c"]; exit_reason="vwap"; realized_R += 0.5*((bar["c"]-entry)/rps); break
            # trail: ratchet stop under each new higher-low once half done
            if half_done:
                cur_stop=max(cur_stop, bar["l"]*(1-SLIP))
        else:
            if bar["h"]>=cur_stop:
                exit_px=cur_stop; exit_reason="stop" if not half_done else "trail"
                realized_R += (0.5 if half_done else 1.0)*((entry-cur_stop)/rps)
                break
            if not half_done and bar["l"]<=t1:
                realized_R += 0.5*1.0
                half_done=True; cur_stop=entry
            if half_done and bar["c"]>bar["vwap"]:
                exit_px=bar["c"]; exit_reason="vwap"; realized_R += 0.5*((entry-bar["c"])/rps); break
            if half_done:
                cur_stop=min(cur_stop, bar["h"]*(1+SLIP))
    else:
        # flat by close (last bar)
        lastc=b[-1]["c"]
        if side=="long": realized_R += (0.5 if half_done else 1.0)*((lastc-entry)/rps)
        else:            realized_R += (0.5 if half_done else 1.0)*((entry-lastc)/rps)
        exit_px=lastc; exit_reason="close"
    if not half_done:
        # never hit +1R; realized_R above already reflects full position exit
        pass
    tr["exit_reason"]=exit_reason; tr["realized_R"]=realized_R
    return tr

# ---------- build candidate trades per day, pick best, size, sequence with PDT ----------
def run(pdt_on=True, max_per_day=1):
    equity=START_EQUITY
    peak=equity; maxdd=0.0
    daytrade_dates=[]      # rolling PDT window
    blotter=[]
    signal_days=[]         # days the universe produced >=1 tradeable signal
    for d in days_all:
        reg=regime_series(d)
        day_long = reg.count("long")
        day_short= reg.count("short")
        cands=[]
        # long candidates only matter if the day had meaningful long-regime; same for short
        for sym in LEADERS:
            if day_long>=3:
                cands += long_triggers(sym,d,reg)
            if day_short>=3:
                cands += short_triggers(sym,d,reg)
        if not cands: continue
        # one entry per symbol (first chronological trigger), then rank by RR*quality
        best_by_sym={}
        for t in sorted(cands,key=lambda x:x["idx"]):
            best_by_sym.setdefault(t["sym"],t)
        ranked=sorted(best_by_sym.values(), key=lambda x:(x["aplus"],x["rr"]),reverse=True)
        # record that this day HAD a tradeable signal (universe found something)
        signal_days.append((d, len(ranked)))
        # PDT check once per day (every entry here is an intraday day-trade)
        if pdt_on:
            recent=[dt for dt in daytrade_dates if _within5(dt,d)]
            if len(recent)>=PDT_LIMIT:
                blotter.append({**ranked[0],"skipped":"PDT_DAY","equity_before":equity,
                                "n_signals_today":len(ranked)})
                continue
        taken=0
        for tr in ranked:
            if taken>=max_per_day: break
            # sizing
            risk_frac = RISK_A if tr["aplus"] else RISK_B
            maxnotion = MAXNOTION_A if tr["aplus"] else MAXNOTION_B
            risk_usd  = equity*risk_frac
            shares    = math.floor(risk_usd/tr["rps"]) if tr["rps"]>0 else 0
            # notional + reserve caps
            shares = min(shares, math.floor(equity*maxnotion/tr["entry"]))
            shares = min(shares, math.floor(equity*(1-RESERVE_FRAC)/tr["entry"]))
            if shares<1:
                tr["skipped"]="too_small"; blotter.append({**tr,"equity_before":equity}); continue
            simulate(tr)
            pnl = tr["realized_R"]*tr["rps"]*shares
            # option-equivalent (put) estimate for short side
            opt_pnl=None
            if tr["side"]=="short":
                prem = tr["entry"]*PUT_PREM_FRAC
                contracts=max(1,math.floor((equity*0.06)/(prem*100)))  # ~6% equity premium budget
                underlying_move = tr["realized_R"]*tr["rps"]           # favorable move per share
                opt_pnl = (underlying_move*PUT_DELTA - prem*0.10)*100*contracts  # delta move minus ~10% theta
            equity += pnl
            peak=max(peak,equity); maxdd=max(maxdd,(peak-equity)/peak)
            daytrade_dates.append(d)
            blotter.append({**tr,"shares":shares,"pnl":round(pnl,2),
                            "opt_pnl":(round(opt_pnl,2) if opt_pnl is not None else None),
                            "equity_before":round(equity-pnl,2),"equity_after":round(equity,2),
                            "risk_usd":round(risk_usd,2)})
            taken+=1
    return dict(equity=equity,maxdd=maxdd,blotter=blotter,signal_days=signal_days)

def _within5(dt,d):
    # within the trailing 5 TRADING days (use index distance in days_all)
    try:
        i_dt=days_all.index(dt); i_d=days_all.index(d)
        return 0 <= (i_d-i_dt) < 5
    except ValueError:
        return False

def stats(res, label):
    filled=[t for t in res["blotter"] if "pnl" in t and "skipped" not in t]
    pdt_days=[t for t in res["blotter"] if t.get("skipped")=="PDT_DAY"]
    wins=[t for t in filled if t["pnl"]>0]; losses=[t for t in filled if t["pnl"]<=0]
    longs=[t for t in filled if t["side"]=="long"]; shorts=[t for t in filled if t["side"]=="short"]
    tot=sum(t["pnl"] for t in filled)
    gross_w=sum(t["pnl"] for t in wins); gross_l=sum(t["pnl"] for t in losses)
    # monthly P&L
    monthly={}
    for t in filled:
        m=t["day"][:7]; monthly[m]=round(monthly.get(m,0)+t["pnl"],2)
    return dict(label=label,
        trades=len(filled), wins=len(wins), losses=len(losses),
        winrate=round(len(wins)/len(filled)*100,1) if filled else 0,
        total_pnl=round(tot,2), ret_pct=round(tot/START_EQUITY*100,2),
        end_equity=round(res["equity"],2), maxdd_pct=round(res["maxdd"]*100,2),
        avg_win=round(statistics.mean([t["pnl"] for t in wins]),2) if wins else 0,
        avg_loss=round(statistics.mean([t["pnl"] for t in losses]),2) if losses else 0,
        profit_factor=round(gross_w/abs(gross_l),2) if gross_l else None,
        longs=len(longs), long_pnl=round(sum(t["pnl"] for t in longs),2),
        long_wr=round(sum(1 for t in longs if t["pnl"]>0)/len(longs)*100,1) if longs else 0,
        shorts=len(shorts), short_pnl=round(sum(t["pnl"] for t in shorts),2),
        short_wr=round(sum(1 for t in shorts if t["pnl"]>0)/len(shorts)*100,1) if shorts else 0,
        signal_days=len(res["signal_days"]),
        pdt_blocked_days=len(pdt_days),
        monthly=monthly)

if __name__=="__main__":
    base = run(pdt_on=True,  max_per_day=1)
    unc  = run(pdt_on=False, max_per_day=2)
    s_base=stats(base,"PDT-constrained (<$25k reality), 1 best/day")
    s_unc =stats(unc, "PDT-unconstrained (>$25k reference), up to 2/day")
    out={"base":s_base,"unconstrained":s_unc,
         "blotter_base":[{k:v for k,v in t.items() if k not in('rps',)} for t in base["blotter"]]}
    (OUTDIR/"results.json").write_text(json.dumps(out,indent=2,default=str))
    # also a compact CSV blotter (base)
    import csv
    with open(OUTDIR/"blotter_base.csv","w",newline="") as fh:
        w=csv.writer(fh)
        w.writerow(["day","sym","side","aplus","entry","stop","target","rr","shares",
                    "realized_R","pnl","opt_pnl","exit_reason","skipped","equity_after"])
        for t in base["blotter"]:
            w.writerow([t.get("day"),t.get("sym"),t.get("side"),t.get("aplus"),
                        round(t.get("entry",0),2),round(t.get("stop",0),2),round(t.get("target",0),2),
                        round(t.get("rr",0),2),t.get("shares",""),round(t.get("realized_R",0),3) if "realized_R" in t else "",
                        t.get("pnl",""),t.get("opt_pnl",""),t.get("exit_reason",""),t.get("skipped",""),
                        t.get("equity_after","")])
    print("=== BASE (PDT-constrained) ===");
    for k,v in s_base.items(): print(f"  {k}: {v}")
    print("=== UNCONSTRAINED (>$25k ref) ===")
    for k,v in s_unc.items(): print(f"  {k}: {v}")
