#!/usr/bin/env python3
"""Copy BTCGate's current coin locks (hack, delisting, exchange tag/warning) from NFIForge into a small
file the NFI8 bot reads. Runs every 5 minutes from cron. Read-only towards NFIForge.

Output: ~/NostalgiaForInfinity/user_data/news/locks.json
  {"source_time": <BTCGate snapshot time>, "written": <now>, "locks": {"SUI/USDC:USDC": "hack", ...}}
If the snapshot cannot be read, the previous file is kept (the bot sees it getting old)."""
import json
import os
import re
import sys
import tempfile
import time

SNAPSHOT = "/home/ubuntu/nfiforge/data/btcgate/snapshot.json"
OUT_DIR = "/home/ubuntu/NostalgiaForInfinity/user_data/news"
KINDS = {1: "warn", 2: "tag", 3: "delist", 4: "hack"}


def main() -> int:
    try:
        with open(SNAPSHOT) as f:
            snap = json.load(f)
    except (OSError, ValueError) as e:
        print(f"news-locks: cannot read snapshot: {e}", file=sys.stderr)
        return 1
    locks = {}
    for pair, row in (snap.get("coins") or {}).items():
        if not row or not row.get("lock"):
            continue
        coin = re.sub(r"^1000+", "", pair.split("/")[0])
        locks[f"{coin}/USDC:USDC"] = KINDS.get(int(row.get("lock_kind") or 0), "lock")
    out = {"source_time": snap.get("time"), "written": time.time(), "locks": locks}
    fd, tmp = tempfile.mkstemp(dir=OUT_DIR, prefix=".locks-")
    with os.fdopen(fd, "w") as f:
        json.dump(out, f)
    os.chmod(tmp, 0o644)
    os.replace(tmp, os.path.join(OUT_DIR, "locks.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
