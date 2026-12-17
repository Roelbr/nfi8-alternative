#!/bin/bash
# usage: run_bn.sh VARIANT N   (Binance OOS 20260805-20261217, point-in-time top-N)
V=$1; N=$2; TR=20260805-20261217; J=${WORK:?set WORK}; MEM=$([ "$N" -gt 40 ] && echo 10g || echo 5g)
R=$J/p80/res/${V}_B${N}_${TR}; mkdir -p $R; chmod 777 $R
docker run --rm --memory $MEM --memory-swap $MEM --cpus 1 \
  -v $J/p80/bn/data:/freqtrade/user_data/data:ro -v $J/bt:/cfg:ro -v $J/p80/cfg:/wl:ro -v $J/strat:/nfi:ro \
  -v $R:/freqtrade/user_data/backtest_results --entrypoint freqtrade freqtrade-ultimate:latest backtesting \
  -c /cfg/config-bn.json -c /cfg/config-nocache.json -c /wl/bn_wl_${TR}_${N}.json -c /cfg/config-combo.json -c /cfg/xp-$V.json \
  --strategy NFI8ExitPlus --strategy-path /nfi -i 5m --fee 0.00045 --timerange $TR --export trades --cache none > $R.log 2>&1
RC=$?; grep -qE "Traceback|Killed|OOM" $R.log && RC="$RC FAIL"
echo "$V B$N $TR rc=$RC $(grep -E 'Total profit %' $R.log | head -1 | tr -s ' ')" >> $J/p80/index.txt
