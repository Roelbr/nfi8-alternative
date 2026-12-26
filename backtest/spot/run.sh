#!/bin/bash
# ./run.sh fut35|spot35 TIMERANGE   (E1 + variant D settings, frozen NFI8 v18.1.77)
set -u
M=$1; TR=$2; B=/home/ubuntu/.claude/jobs/f565e691/tmp/btspot
S=/home/ubuntu/nfi8-archive/job-f565e691/strat
FEE=0.00045; [ "$M" = spot35 ] && FEE=0.001
RUN=$B/out/${M}_${TR}; mkdir -p $RUN; chmod 777 $RUN
docker run --rm --memory 5g --memory-swap 5g --cpus 1 \
  -v $B/data:/freqtrade/user_data/data:ro -v $B/cfg:/cfg:ro -v $S:/nfi:ro -v $RUN:/freqtrade/user_data/backtest_results \
  --entrypoint freqtrade freqtrade-ultimate:latest backtesting \
  -c /cfg/config-bn-$M.json -c /cfg/config-variant-d.json -c /cfg/config-nocache.json -c /cfg/xp-E1.json \
  --strategy NFI8ExitPlus --strategy-path /nfi -i 5m --fee $FEE --timerange "$TR" \
  --export trades --cache none > $RUN.log 2>&1
echo "$M $TR rc=$? $(grep -E 'Total profit %' $RUN.log | head -1)" >> $B/out/index.txt
