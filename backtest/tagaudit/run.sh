#!/bin/bash
# usage: run.sh TIMERANGE [bn]   live config (D + E1 + stale + 120 off + stop -0.5), wallet 500, NFI v18.1.118
TR=$1; M=${2:-hl}; J=${J:?set J to the work dir with bt/ and p80/}; T=${T:-$J/tagaudit}; HL_DATA=${HL_DATA:?set HL_DATA}
if [ "$M" = bn ]; then DATA=$J/p80/bn/data; BASE=/cfg/config-bn.json; WL=/wl/bn_wl_${TR}_40.json; N=BN
else DATA=$HL_DATA; BASE=/cfg/config-bt.json; WL=/wl/hl_wl_${TR}_40.json; N=HL; fi
R=$T/res/${N}_${TR}; mkdir -p $R; chmod 777 $R
docker run --rm --memory 5g --memory-swap 5g --cpus 1 \
  -v $DATA:/freqtrade/user_data/data:ro -v $J/bt:/cfg:ro -v $J/p80/cfg:/wl:ro -v $T/strat:/nfi:ro -v $T/cfg:/arm:ro \
  -v $R:/freqtrade/user_data/backtest_results --entrypoint freqtrade freqtrade-nfi8:2026.11-4 backtesting \
  -c $BASE -c /cfg/config-nocache.json -c $WL -c /arm/live.json \
  --strategy NFI8ExitPlus --strategy-path /nfi -i 5m --fee 0.00045 --timerange $TR --export trades --cache none > $R.log 2>&1
RC=$?; grep -qE "Traceback|Killed|OOM" $R.log && RC="$RC FAIL"
echo "$N $TR rc=$RC $(grep -E 'Total profit %' $R.log | head -1 | tr -s ' ')" >> $T/index.txt
