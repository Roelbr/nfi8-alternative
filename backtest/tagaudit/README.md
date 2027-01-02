# BT-18: per-tag audit of the live setup

Live config (`cfg/live.json`: variant D + E1 + stale exit + tag 120 off + stop -0.50, wallet 500; no
keys in it), NostalgiaForInfinityX8 v18.1.118 + NFI8ExitPlus, Hyperliquid 2025-04 → 2026-08 in four
blocks (point-in-time top 40) + Binance 2026-08-05 → 12-17, fee 0.045 %.

```bash
export J=<work dir with bt/ (config-bt.json, config-bn.json, config-nocache.json) and p80/ (cfg/ whitelists, bn/data)>
export HL_DATA=<Freqtrade data dir with hyperliquid/futures>
export T=<this folder>; mkdir -p $T/strat $T/res
cp NostalgiaForInfinityX8.py NFI8ExitPlus.py $T/strat/   # v18.1.118, sha256 in nfi_x8_v18.1.118_sha256.txt
printf '%s\n' 20250401-20250801 20250801-20251201 20251201-20260401 20260401-20260805 "20260805-20261217 bn" | xargs -P 2 -L 1 ./run.sh
python3 audit.py $T/res                      # per-tag table + flagged actions
docker run --rm -i --entrypoint python3 -v $T:/t -v $HL_DATA:/d:ro freqtrade-nfi8:2026.11-4 /t/trace173.py FARTCOIN@2025-07-23
```

`audit-v118.txt` (this run), `audit-bt15.txt` (BT-15 trades, v18.1.104) and `audit-bt17-plain.txt`
(plain NFI8 defaults, BT-17 base) hold the outputs of 2027-01-02.
