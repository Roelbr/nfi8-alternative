#!/bin/bash
B=/home/ubuntu/.claude/jobs/f565e691/tmp/btspot
dl() { docker run --rm --memory 2g --network host -v $B/data:/freqtrade/user_data/data -v $B/cfg:/cfg:ro --entrypoint freqtrade freqtradeorg/freqtrade:2026.11 download-data -c /cfg/$1 --data-format-ohlcv feather "${@:2}"; }
for M in fut35 spot35; do
  dl config-bn-$M.json -t 1d --timerange 20230101-20261218
  dl config-bn-$M.json -t 4h --timerange 20241001-20261218
  dl config-bn-$M.json -t 5m 15m 1h --timerange 20250201-20261218
done
echo DOWNLOAD-DONE
