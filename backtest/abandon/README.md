# BT-17: stake_abandon on plain NFI8

Plain NostalgiaForInfinityX8 v18.1.118 with NFI's defaults (3x, v4 stops off), Hyperliquid futures,
point-in-time top 40 per block, fee 0.045 %, wallet 10 000, four blocks 2025-04 → 2026-08.
Arms: `base` (no stake_abandon) and `stake_abandon_loss_ratio_futures` 0.10 / 0.20 / 0.40 (`cfg/`).

```bash
export J=<work dir with bt/ (config-bt.json, config-nocache.json) and p80/cfg/ (hl_wl_<block>_40.json)>
export HL_DATA=<Freqtrade data dir with hyperliquid/futures feather files>
export A=<this folder>; mkdir -p $A/strat
cp NostalgiaForInfinityX8.py $A/strat/   # v18.1.118, sha256 in nfi_x8_v18.1.118_sha256.txt
for a in base 0.10 0.20 0.40; do for t in 20250401-20250801 20250801-20251201 20251201-20260401 20260401-20260805; do
  echo "$a $t"; done; done | xargs -P 2 -L 1 ./run.sh
python3 summary.py $A/res
```

`index.txt` and `summary.txt` hold the results of the run on 2027-01-01.
