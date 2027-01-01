#!/bin/bash
# usage: run.sh ARM TIMERANGE   ARM = base | 0.10 | 0.20 | 0.40 (stake_abandon_loss_ratio); plain NFI8 defaults, HL data, top 40
ARM=$1; TR=$2; J=${J:?set J to the work dir with bt/ and p80/cfg/}; A=${A:-$J/abandon}; HL_DATA=${HL_DATA:?set HL_DATA}
R=$A/res/${ARM}_${TR}; mkdir -p $R; chmod 777 $R
docker run --rm --memory 5g --memory-swap 5g --cpus 1 \
  -v $HL_DATA:/freqtrade/user_data/data:ro -v $J/bt:/cfg:ro -v $J/p80/cfg:/wl:ro \
  -v $A/strat:/nfi:ro -v $A/cfg:/arm:ro -v $R:/freqtrade/user_data/backtest_results \
  --entrypoint freqtrade freqtrade-nfi8:2026.11-4 backtesting \
  -c /cfg/config-bt.json -c /cfg/config-nocache.json -c /wl/hl_wl_${TR}_40.json -c /arm/arm-$ARM.json \
  --strategy NostalgiaForInfinityX8 --strategy-path /nfi -i 5m --fee 0.00045 --timerange $TR --export trades --cache none > $R.log 2>&1
RC=$?; grep -qE "Traceback|Killed|OOM" $R.log && RC="$RC FAIL"
echo "$ARM $TR rc=$RC $(grep -E 'Total profit %' $R.log | head -1 | tr -s ' ')" >> $A/index.txt
