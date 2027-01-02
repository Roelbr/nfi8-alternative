import zipfile,json,glob,pandas as pd,sys
T=[]
for zp in glob.glob('/t/res/*/*.zip'):
    z=zipfile.ZipFile(zp); n=[x for x in z.namelist() if x.endswith('.json') and 'config' not in x and 'meta' not in x][0]
    T+=list(json.load(z.open(n))['strategy'].values())[0]['trades']
want=sys.argv[1:]
for t in T:
    key=f"{t['pair'].split('/')[0]}@{t['open_date'][:10]}"
    if key not in want: continue
    coin=t['pair'].split('/')[0]
    d=pd.read_feather(f'/d/hyperliquid/futures/{coin}_USDC_USDC-5m-futures.feather')
    o=pd.Timestamp(t['open_date']); c=pd.Timestamp(t['close_date'])
    ords=sorted(t['orders'],key=lambda x:x['order_filled_timestamp'])
    print('==',coin,'short' if t['is_short'] else 'long',t['enter_tag'],t['open_date'][:16],'->',t['close_date'][:16],round(t['profit_abs'],1),t['exit_reason'])
    for x in ords: print('   ',str(pd.Timestamp(x['order_filled_timestamp'],unit='ms',tz='UTC'))[:16],'entry' if x['ft_is_entry'] else 'exit ',x['safe_price'],round(x['cost'],1),x['ft_order_tag'])
    w=d[(d.date>=o)&(d.date<=c)]
    amt=cost=0; best=-9; bt=None; i=0; sgn=-1 if t['is_short'] else 1
    for _,r in w.iterrows():
        while i<len(ords) and pd.Timestamp(ords[i]['order_filled_timestamp'],unit='ms',tz='UTC')<=r.date:
            x=ords[i]
            if x['ft_is_entry']: amt+=x['amount']; cost+=x['amount']*x['safe_price']
            else:
                cost*= (amt-x['amount'])/amt if amt else 0; amt-=x['amount']
            i+=1
        if amt>0:
            p=sgn*(r.close/(cost/amt)-1)
            if p>best: best=p; bt=r.date
    print('    best CLOSED 5m candle vs running avg entry: %+.2f%% at %s'%(best*100,str(bt)[:16]))
