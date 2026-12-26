import json, zipfile, glob, os
import pandas as pd, numpy as np
B="/b/out"
def load(m):
    rows=[]; blocks=[]
    for d in sorted(glob.glob(f"{B}/{m}_*")):
        if not os.path.isdir(d): continue
        z=[f for f in glob.glob(d+"/*.zip")][0]
        with zipfile.ZipFile(z) as zf:
            j=json.loads(zf.read([n for n in zf.namelist() if n.endswith(".json") and "config" not in n and "_" in n][0]))
        s=j["strategy"]["NFI8ExitPlus"]
        tr=pd.DataFrame(s["trades"]); tr["block"]=os.path.basename(d).split("_")[1]
        blocks.append(dict(block=tr.block.iloc[0], ret=s["profit_total"]*100, trades=len(tr), dd=s.get("max_drawdown_account",0)*100,
                           shorts=int(tr.is_short.sum()), start=s["starting_balance"]))
        rows.append(tr)
    return pd.concat(rows), pd.DataFrame(blocks)
F,fb=load("fut35"); S,sb=load("spot35")
print("FUTURES per block\n",fb.round(1).to_string(index=False)); print("SPOT per block\n",sb.round(1).to_string(index=False))
def comp(b): return (np.prod(1+b.ret/100)-1)*100
print(f"compounded: fut {comp(fb):.0f}%  spot {comp(sb):.0f}%  worst-block DD fut {fb.dd.max():.1f}% spot {sb.dd.max():.1f}%")
for X in (F,S):
    X["open"]=pd.to_datetime(X.open_date,utc=True); X["close"]=pd.to_datetime(X.close_date,utc=True); X["coin"]=X.pair.str.split("/").str[0]
# overlap: share of spot trade-time during which a futures LONG in the same coin is open
def overlap(a,b,cond):
    tot=0; ov=0
    for _,t in a.iterrows():
        dur=(t.close-t.open).total_seconds(); tot+=dur
        o=b[(b.coin==t.coin)&cond(b)&(b.open<t.close)&(b.close>t.open)]
        iv=sorted((max(x.open,t.open),min(x.close,t.close)) for _,x in o.iterrows())
        cur=None;s=0
        for st,en in iv:
            if cur and st<=cur[1]: cur=(cur[0],max(cur[1],en))
            else:
                if cur: s+=(cur[1]-cur[0]).total_seconds()
                cur=(st,en)
        if cur: s+=(cur[1]-cur[0]).total_seconds()
        ov+=s
    return ov/tot*100
print(f"spot time with a futures long in the same coin: {overlap(S,F,lambda b: ~b.is_short):.0f}%")
print(f"futures-long time with a spot trade in the same coin: {overlap(F[~F.is_short],S,lambda b: b.is_short==b.is_short):.0f}%")
sp=set(zip(S.coin,S.open.dt.floor('h'))); fl=F[~F.is_short]
same=sum(1 for c,o in zip(S.coin,S.open) if ((fl.coin==c)&((fl.open-o).abs()<=pd.Timedelta('1h'))).any())
print(f"spot entries within 1 h of a futures long entry in the same coin: {same}/{len(S)} ({same/len(S)*100:.0f}%)")
# daily closed pnl as % of block start balance
def daily(X,sb):
    X=X.copy(); X["pct"]=X.profit_abs/10000*100
    return X.groupby(X.close.dt.floor('D')).pct.sum()
idx=pd.date_range("2025-04-01","2026-12-17",freq="D",tz="UTC")
df=pd.DataFrame({"fut":daily(F,fb),"spot":daily(S,sb)}).reindex(idx).fillna(0)
print(f"correlation daily pnl {df.fut.corr(df.spot):.2f}; weekly {df.resample('W').sum().corr().iloc[0,1]:.2f}")
def dd(x):
    c=x.cumsum(); return (c-c.cummax()).min()
for name,w in (("100% futures",1.0),("50/50",0.5),("70/30",0.7),("100% spot",0.0)):
    p=w*df.fut+(1-w)*df.spot; print(f"{name:13s} return {p.sum():6.1f}%  closed-DD {dd(p):6.1f}%  ret/DD {p.sum()/-dd(p):5.1f}")
# worst futures weeks: what did spot do
wk=df.resample('W').sum(); print("worst 5 futures weeks:\n", wk.nsmallest(5,'fut').round(2).to_string())
print("worst 5 spot weeks:\n", wk.nsmallest(5,'spot').round(2).to_string())
print("spot exits:", S.exit_reason.str.split(' ').str[0].value_counts().head(6).to_dict())
print("fut exits:", F.exit_reason.str.split(' ').str[0].value_counts().head(6).to_dict())
print("spot max open trades duration days:", round(S.trade_duration.max()/1440,1), " fut:", round(F.trade_duration.max()/1440,1))
