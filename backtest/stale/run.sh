#!/bin/bash
# usage: run.sh ARM TIMERANGE [bn]   ARM = OFF (live: stale exit off) | ON (stale exit on, 14 d)
ARM=$1; TR=$2; M=${3:-hl}; J=${J:?set J to the work dir with bt/, p80/cfg/ and p80/bn/data}; S=$J/stale
if [ "$M" = bn ]; then DATA=$J/p80/bn/data; BASE=/cfg/config-bn.json; WL=/wl/bn_wl_${TR}_40.json; T=BN
else DATA=${HL_DATA:?set HL_DATA}; BASE=/cfg/config-bt.json; WL=/wl/hl_wl_${TR}_40.json; T=HL; fi
R=$S/res/${ARM}_${T}_${TR}; mkdir -p $R; chmod 777 $R
docker run --rm --memory 5g --memory-swap 5g --cpus 1 \
  -v $DATA:/freqtrade/user_data/data:ro -v $J/bt:/cfg:ro -v $J/p80/cfg:/wl:ro -v $S/strat:/nfi:ro -v $S/cfg:/arm:ro \
  -v $R:/freqtrade/user_data/backtest_results --entrypoint freqtrade freqtrade-ultimate:latest backtesting \
  -c $BASE -c /cfg/config-nocache.json -c $WL -c /arm/arm-$ARM.json -c /cfg/xp-E1.json \
  --strategy NFI8ExitPlus --strategy-path /nfi -i 5m --fee 0.00045 --timerange $TR --export trades --cache none > $R.log 2>&1
RC=$?; grep -qE "Traceback|Killed|OOM" $R.log && RC="$RC FAIL"
echo "$ARM $T $TR rc=$RC $(grep -E 'Total profit %' $R.log | head -1 | tr -s ' ')" >> $S/index.txt
