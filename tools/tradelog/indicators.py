"""Run NFI8's own populate_indicators on stored candles (inside the freqtrade image).

Usage: indicators.py <config1.json,config2.json,...> <strategy_dir> <datadir> <out_dir> <PAIR> [<PAIR> ...]
Writes <out_dir>/<COIN>-5m-ind.feather with every NFI8 indicator column.
"""

import sys
from pathlib import Path

from freqtrade.configuration import Configuration
from freqtrade.data.dataprovider import DataProvider
from freqtrade.data.history import load_pair_history
from freqtrade.enums import CandleType, RunMode
from freqtrade.resolvers import StrategyResolver


def main():
    cfg, sdir, ddir, out = sys.argv[1:5]
    pairs = sys.argv[5:]
    config = Configuration.from_files(cfg.split(","))
    config.update({"strategy": "NostalgiaForInfinityX8", "strategy_path": sdir, "datadir": Path(ddir) / "hyperliquid",
                   "runmode": RunMode.PLOT, "exchange": {**config["exchange"], "pair_whitelist": pairs}})
    strategy = StrategyResolver.load_strategy(config)
    dp = DataProvider(config, None)
    strategy.dp = dp
    strategy.ft_bot_start()
    Path(out).mkdir(parents=True, exist_ok=True)
    for pair in pairs:
        df = load_pair_history(pair=pair, timeframe="5m", datadir=Path(ddir) / "hyperliquid",
                               candle_type=CandleType.FUTURES, data_format="feather")
        res = strategy.advise_indicators(df, {"pair": pair})
        res = strategy.advise_entry(res, {"pair": pair})
        res.reset_index(drop=True).to_feather(Path(out) / f"{pair.split('/')[0]}-5m-ind.feather")
        print(pair, len(res), "rows,", len(res.columns), "columns", flush=True)


if __name__ == "__main__":
    main()
