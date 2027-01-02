#!/bin/bash
# Update the trade log from the live bot's database (NFI8-live, since 2027-01-01).
# Usage: tools/tradelog/run.sh            (needs docker and sudo read access to the bot's files)
# Env:   BOT_DIR (default ~/NostalgiaForInfinity), WORK (default /tmp/tradelog-work)
# The paused dry run (2026-12-03 .. 2027-01-01) is only re-rendered from its stored facts.
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
BOT_DIR=${BOT_DIR:-$HOME/NostalgiaForInfinity}
WORK=${WORK:-/tmp/tradelog-work}
DB=$BOT_DIR/user_data/NFI8-live-tradesv3.sqlite
IMG=freqtrade-ultimate:latest
mkdir -p "$WORK/data" "$WORK/ind" "$WORK/nfi"
mkdir -p "$REPO/data/tradelog/live" "$REPO/docs/tradelog/live" "$REPO/tools/tradelog/notes/live"
chmod 777 "$WORK/data" "$WORK/ind" "$REPO/data/tradelog" "$REPO/docs/tradelog" "$REPO/data/tradelog/live" "$REPO/docs/tradelog/live" 2>/dev/null || true

# 1. read-only copy of the trade DB (the bot keeps it open in WAL mode)
for e in "" -wal -shm; do [ -f "$DB$e" ] && sudo cp "$DB$e" "$WORK/db$e"; done
sudo chown "$(id -u)" "$WORK"/db*
# fold the WAL into the copy so the container can read it without write access
python3 -c "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute('pragma wal_checkpoint(TRUNCATE)'); c.execute('pragma journal_mode=DELETE'); c.close()" "$WORK/db"
chmod 644 "$WORK/db"
cp "$BOT_DIR/NostalgiaForInfinityX8.py" "$WORK/nfi/"

# 2. coins that need (new) facts: open trades and closed trades without a facts file
COINS=$(python3 - "$WORK/db" "$REPO/data/tradelog/live" <<'PY'
import json, sqlite3, sys, os
con = sqlite3.connect(sys.argv[1])
need = set()
for tid, pair, is_open in con.execute("select id, pair, is_open from trades"):
    fp = f"{sys.argv[2]}/{tid:03d}.json"
    # rebuild open trades, new trades, and trades that closed after their page was made
    if is_open or not os.path.exists(fp) or json.load(open(fp)).get("is_open"):
        need.add(pair.split("/")[0])
print(" ".join(sorted(need)))
PY
)
if [ -n "$COINS" ]; then
  echo "coins: $COINS"
  # 3. fresh candles (gentle: 12 s between requests, the bot shares the rate limit)
  docker run --rm --memory 1g --entrypoint python3 -v "$REPO/tools/tradelog:/tl:ro" -v "$WORK/data:/d" $IMG \
    /tl/fetch.py /d --force BTC $COINS
  # 4. NFI8's own indicators
  PAIRS=""; for c in $COINS; do PAIRS="$PAIRS $c/USDC:USDC"; done
  docker run --rm --memory 4g --cpus 1 --entrypoint python3 -v "$REPO/tools/tradelog:/tl:ro" -v "$REPO/backtest:/cfg:ro" \
    -v "$WORK/nfi:/nfi:ro" -v "$WORK/data:/d:ro" -v "$WORK/ind:/o" $IMG \
    /tl/indicators.py /cfg/config-bt.json,/cfg/config-nocache.json,/cfg/config-variant-d.json /nfi /d /o $PAIRS 2>&1 | grep 'rows,' || true
  # 5. coin icons
  for c in $COINS; do
    f="$REPO/docs/assets/coins/$c.svg"
    [ -f "$f" ] || curl -sf -o "$f" "https://app.hyperliquid.xyz/coins/$c.svg" || echo "no icon for $c"
  done
fi
# 6. facts and pages
docker run --rm --memory 2g --entrypoint python3 -v "$REPO:/repo" -v "$WORK:/t" $IMG \
  /repo/tools/tradelog/build.py /t/db /t/data /t/ind /repo --set live
docker run --rm --memory 1g --entrypoint python3 -v "$REPO:/repo" $IMG \
  /repo/tools/tradelog/build.py - - - /repo --set paper
