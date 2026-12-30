# BT-16: BTCGate news locks vs backtest trades

Read-only event study. Rebuilds BTCGate's lock periods from its own announcement archive with its own
parser (`btcgate.announcements`, inside the NFIForge image) and matches them with kept backtest trades.

    # copy of NFIForge's btcgate_monitor.sqlite as /w/ann.sqlite, results as /r1, /r2, /r3
    docker run --rm --memory 2g --network none --entrypoint python3 -v WORK:/w -v RESULTS:/r1:ro \
      nfiforge:local /w/study.py "BT-15 current=/r1/ON_*"
    # same mounts: trades already open when a lock started
    docker run ... nfiforge:local /w/during.py "BT-15 current=/r1/ON_*"
