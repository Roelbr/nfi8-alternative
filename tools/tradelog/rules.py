"""What NFI8's modes, entry conditions and exit names mean, for the trade log.

Entry rules list only the core "Logic" block of each NFI8 condition (the part that fires the
signal). Every condition also has a long list of protections (do-not-buy filters); those are
summarised, not listed. Columns are the ones NFI8's populate_indicators produces.
"""

MODES = [
    # (tags, side, name, what it does)
    (range(1, 14), "long", "Normal mode", "buys a sharp dip in an otherwise normal market and sells on a modest bounce"),
    (range(21, 27), "long", "Pump mode", "buys dips in coins that pumped recently"),
    (range(41, 54), "long", "Quick mode", "short in-and-out dip buys"),
    (range(61, 69), "long", "Rebuy mode", "buys a dip with planned rebuys (DCA) further down"),
    (range(81, 83), "long", "High-profit mode", "buys dips with a higher profit target"),
    (range(101, 111), "long", "Rapid mode", "fast trades on short-term oversold moments"),
    (range(120, 121), "long", "Grind mode", "buys and then grinds the position with many small buys and sells"),
    (range(121, 122), "long", "BTC mode", "dip buys on BTC"),
    (range(141, 146), "long", "Top coins mode", "dip buys only in the largest coins by volume"),
    (range(161, 200), "long", "Scalp mode", "very short trades on sharp moves"),
    (range(501, 507), "short", "Normal mode (short)", "sells a pop in a weak market"),
    (range(521, 527), "short", "Pump mode (short)", "shorts after a pump"),
    (range(541, 551), "short", "Quick mode (short)", "short in-and-out shorts"),
    (range(561, 564), "short", "Trend breakdown mode (short)", "shorts a breakdown in a downtrend, with planned adds"),
    (range(581, 583), "short", "High-profit mode (short)", "shorts with a higher profit target"),
    (range(601, 611), "short", "Rapid mode (short)", "fast shorts that fade a short-lived pop"),
    (range(620, 621), "short", "Grind mode (short)", "short with grinding"),
    (range(641, 643), "short", "Top coins mode (short)", "shorts in the largest coins"),
    (range(661, 672), "short", "Scalp mode (short)", "very short shorts on sharp drops"),
]


def mode_of(tag: int):
    for tags, side, name, what in MODES:
        if tag in tags:
            return name, what
    return "Unknown mode", ""


# Entry rules: tag -> (title, [(label, value_fn, op, threshold_fn, plain meaning)])
# value_fn / threshold_fn get (row, prev, df_upto) and return a float.
def c(name):
    return lambda r, p, h: r.get(name)


def pc(name, n=1):
    return lambda r, p, h: h[name].iloc[-1 - n] if len(h) > n else None


def k(v):
    return lambda r, p, h: v


ENTRY = {
    1: ("Condition #1 — Normal mode (long)", [
        ("EMA 26 vs EMA 12", c("EMA_26"), ">", c("EMA_12"), "the fast average is below the slow one: a downswing"),
        ("Gap EMA 26 − EMA 12", lambda r, p, h: r["EMA_26"] - r["EMA_12"], ">", lambda r, p, h: r["open"] * 0.034, "a deep drop (> 3.4 % of the price)"),
        ("Same gap one candle earlier", lambda r, p, h: p["EMA_26"] - p["EMA_12"], ">", lambda r, p, h: r["open"] / 100, "the drop was already under way (> 1 %)"),
        ("Close vs lower Bollinger band × 0.999", c("close"), "<", lambda r, p, h: r["BBL_20_2.0"] * 0.999, "closing below the band: stretched to the downside"),
    ]),
    2: ("Condition #2 — Normal mode (long)", [
        ("Aroon up (14)", c("AROONU_14"), "<", k(30), "no new highs lately: the coin is weak"),
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(30), "short-term oversold"),
        ("Aroon up (14), 15m", c("AROONU_14_15m"), "<", k(50), "also weak on 15 minutes"),
        ("Close vs EMA 20 × 0.948", c("close"), "<", lambda r, p, h: r["EMA_20"] * 0.948, "more than 5.2 % below its 20-candle average"),
    ]),
    4: ("Condition #4 — Normal mode (long)", [
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("Aroon up (14), 15m", c("AROONU_14_15m"), "<", k(25), "also weak on 15 minutes"),
        ("Close vs EMA 9 × 0.946", c("close"), "<", lambda r, p, h: r["EMA_9"] * 0.946, "more than 5.4 % below the 9-candle average"),
        ("Close vs EMA 20 × 0.960", c("close"), "<", lambda r, p, h: r["EMA_20"] * 0.960, "and 4 % below the 20-candle average"),
    ]),
    6: ("Condition #6 — Normal mode (long)", [
        ("RSI (20) falling", c("RSI_20"), "<", lambda r, p, h: p["RSI_20"], "momentum still turning down"),
        ("RSI (3)", c("RSI_3"), "<", k(46), "short-term weak"),
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(20), "short-term oversold"),
        ("Aroon up (14), 15m", c("AROONU_14_15m"), "<", k(50), "also weak on 15 minutes"),
        ("Close vs SMA 16 × 0.960", c("close"), "<", lambda r, p, h: r["SMA_16"] * 0.960, "more than 4 % below its 16-candle average"),
    ]),
    63: ("Condition #63 — Rebuy mode (long)", [
        ("RSI (3)", c("RSI_3"), "<", k(50), "short-term momentum down"),
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("EMA 26 − EMA 12", lambda r, p, h: r["EMA_26"] - r["EMA_12"], ">", lambda r, p, h: r["open"] * 0.022, "the fast average is well below the slow one: a sharp drop (> 2.2 %)"),
        ("Same gap one candle earlier", lambda r, p, h: p["EMA_26"] - p["EMA_12"], ">", lambda r, p, h: r["open"] / 100, "the drop was already under way (> 1 %)"),
    ]),
    120: ("Condition #120 — Grind mode (long)", [
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(20), "short-term oversold"),
        ("Williams %R (14)", c("WILLR_14"), "<", k(-80), "near the bottom of its recent range"),
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("Close vs EMA 20 × 0.978", c("close"), "<", lambda r, p, h: r["EMA_20"] * 0.978, "more than 2.2 % below its 20-candle average"),
    ]),
    141: ("Condition #141 — Top coins mode (long)", [
        ("RSI (20) falling", c("RSI_20"), "<", lambda r, p, h: p["RSI_20"], "momentum still turning down"),
        ("RSI (3)", c("RSI_3"), "<", k(30), "very short-term oversold"),
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("Close vs SMA 16 × 0.960", c("close"), "<", lambda r, p, h: r["SMA_16"] * 0.96, "more than 4 % below its 16-candle average"),
    ]),
    142: ("Condition #142 — Top coins mode (long)", [
        ("RSI (4)", c("RSI_4"), "<", k(46), "short-term momentum down"),
        ("RSI (20) falling", c("RSI_20"), "<", lambda r, p, h: p["RSI_20"], "momentum still turning down"),
        ("Close vs SMA 16 × 0.960", c("close"), "<", lambda r, p, h: r["SMA_16"] * 0.96, "more than 4 % below its 16-candle average"),
        ("RSI (3)", c("RSI_3"), ">", k(5), "not in free fall"),
    ]),
    143: ("Condition #143 — Top coins mode (long)", [
        ("RSI (3)", c("RSI_3"), "<", k(40), "short-term momentum down"),
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(20), "short-term oversold"),
        ("EMA 26 − EMA 12", lambda r, p, h: r["EMA_26"] - r["EMA_12"], ">", lambda r, p, h: r["open"] * 0.020, "a sharp drop: fast average > 2 % below the slow one"),
        ("Same gap one candle earlier", lambda r, p, h: p["EMA_26"] - p["EMA_12"], ">", lambda r, p, h: r["open"] / 100, "the drop was already under way (> 1 %)"),
    ]),
    144: ("Condition #144 — Top coins mode (long)", [
        ("Williams %R (14)", c("WILLR_14"), "<", k(-50), "in the lower half of its recent range"),
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(30), "short-term oversold"),
        ("Stochastic RSI K, 1h", c("STOCHRSIk_14_14_3_3_1h"), "<", k(40), "also low on the hourly chart"),
        ("Bollinger width 1h (%)", c("BBB_20_2.0_1h"), ">", k(12), "the hourly market is volatile enough to bounce"),
        ("Highest close of last 48 candles", lambda r, p, h: h["close"].iloc[-48:].max(), "≥", lambda r, p, h: r["close"] * 1.10, "price is at least 10 % below its high of the last 4 hours"),
    ]),
    145: ("Condition #145 — Top coins mode (long)", [
        ("RSI (14)", c("RSI_14"), "<", k(36), "oversold"),
        ("Bollinger (40) half-width", c("BBD_40_2.0"), ">", lambda r, p, h: r["close"] * 0.02, "bands wide enough (> 2 % of price)"),
        ("Candle move |close − previous|", lambda r, p, h: abs(r["close"] - p["close"]), ">", lambda r, p, h: r["close"] * 0.02, "a big candle (> 2 %)"),
        ("Distance close to lower band", c("BBT_40_2.0"), "<", lambda r, p, h: r["BBD_40_2.0"] * 0.3, "close hugging the lower Bollinger band"),
        ("Close vs previous lower band", c("close"), "<", lambda r, p, h: p["BBL_40_2.0"], "closed below the band"),
        ("Close vs previous close", c("close"), "≤", lambda r, p, h: p["close"], "still falling"),
    ]),
    64: ("Condition #64 — Pullback in an uptrend (long)", [
        ("RSI (14)", c("RSI_14"), "<", k(45), "momentum has cooled off"),
        ("Williams %R (14)", c("WILLR_14"), "<", k(-70), "price near the bottom of its recent range"),
        ("Stochastic RSI %K", c("STOCHRSIk_14_14_3_3"), "<", k(30), "short-term oversold"),
        ("Stochastic RSI %K, 15m", c("STOCHRSIk_14_14_3_3_15m"), "<", k(80), "not overbought on 15 minutes"),
        ("Aroon up, 15m", c("AROONU_14_15m"), "<", k(90), "no fresh 15-minute high"),
        ("Close vs EMA 12", c("close"), "<", c("EMA_12"), "a pullback below the short-term average…"),
        ("Close vs EMA 200", c("close"), ">", c("EMA_200"), "…while above the long-term average: uptrend"),
        ("Close vs lower Bollinger band × 1.01", c("close"), ">", lambda r, p, h: r["BBL_20_2.0"] * 1.01, "not a crash through the band"),
        ("RSI (3)", c("RSI_3"), ">", k(10), "not in free fall"),
        ("RSI (3), 15m", c("RSI_3_15m"), ">", k(20), "not in free fall on 15 minutes"),
    ]),
    163: ("Condition #163 — Scalp mode (long)", [
        ("RSI (14)", c("RSI_14"), "<", k(30), "oversold"),
        ("Aroon up (14)", c("AROONU_14"), "<", k(25), "no new highs lately"),
        ("Aroon down (14)", c("AROOND_14"), ">", k(75), "fresh lows: a clear dip"),
        ("Stochastic RSI K", c("STOCHRSIk_14_14_3_3"), "<", k(20), "short-term oversold"),
        ("EMA 9 vs EMA 26 × 0.982", c("EMA_9"), "<", lambda r, p, h: r["EMA_26"] * 0.982, "fast average more than 1.8 % below the slow one"),
        ("Close vs SMA 9", c("close"), "<", c("SMA_9"), "still below its 9-candle average"),
    ]),
    171: ("Condition #171 — Pump hunter (long)", [
        ("Change over 24 h (ROC 288, %)", c("ROC_288"), "<", k(8), "not already pumped"),
        ("Close vs open × 1.002", c("close"), ">", lambda r, p, h: r["open"] * 1.002, "a green candle with a real body"),
        ("Close vs middle of the candle", c("close"), ">", lambda r, p, h: (r["high"] + r["low"]) / 2, "closing in its upper half"),
        ("Close vs previous 48-candle high", c("close"), ">", lambda r, p, h: p["close_max_48"], "breaking above the 4-hour high…"),
        ("Previous close vs that high", lambda r, p, h: p["close"], "≤", lambda r, p, h: p["close_max_48"], "…on this very candle"),
        ("Relative volume", c("VOL_REL"), ">", k(4), "explosive volume"),
    ]),
    173: ("Condition #173 — Hammer candle in an uptrend (long)", [
        ("Close vs lowest close of 48 candles × 1.03", c("close"), "<", lambda r, p, h: r["close_min_48"] * 1.03, "within 3 % of the 4-hour low: a dip"),
        ("RSI (3)", c("RSI_3"), "<", k(40), "short-term washed out"),
        ("Hammer candle", c("PB_HAMMER"), ">", k(0.5), "long lower wick, tiny upper wick: the drop was bought back"),
        ("EMA 12 vs EMA 200, 4h", c("EMA_12_4h"), ">", c("EMA_200_4h"), "4-hour trend is up"),
        ("Close vs daily EMA 200", c("close"), ">", c("EMA_200_1d"), "above the long-term average"),
    ]),
    562: ("Condition #562 — Trend breakdown mode (short)", [
        ("RSI (3)", c("RSI_3"), "<", k(20), "very short-term momentum down"),
        ("RSI (3), 15m", c("RSI_3_15m"), "<", k(35), "also down on 15 minutes"),
        ("RSI (14)", c("RSI_14"), "between", lambda r, p, h: (15, 32), "weak but not yet capitulated"),
        ("Chaikin money flow (20)", c("CMF_20"), "<", k(-0.08), "money flowing out"),
        ("OBV change 15m (%)", c("OBV_change_pct_15m"), "<", k(0), "volume confirms selling"),
        ("EMA 12 vs EMA 26", c("EMA_12"), "<", lambda r, p, h: r["EMA_26"], "short-term trend down"),
        ("Close vs lower Bollinger band", c("close"), "<", lambda r, p, h: r["BBL_20_2.0"], "breaking down below the band"),
    ]),
    605: ("Condition #605 — Williams %R snapback (short)", [
        ("Change over the last day (%)", c("change_pct_1d"), "<", k(-5), "yesterday was a clearly weak day"),
        ("RSI (3), daily", c("RSI_3_1d"), ">", k(20), "but not a capitulation day"),
        ("Williams %R (14), 1h", c("WILLR_14_1h"), ">", k(-10), "the hourly chart pops into overbought…"),
        ("Williams %R 1h, an hour earlier", pc("WILLR_14_1h", 12), "≤", k(-10), "…which it was not an hour ago"),
        ("EMA 12 vs EMA 200, 4h", c("EMA_12_4h"), "<", lambda r, p, h: r["EMA_200_4h"], "the 4-hour trend is down"),
        ("Close vs EMA 200, daily", c("close"), "<", lambda r, p, h: r["EMA_200_1d"], "below the long-term trend"),
    ]),
    669: ("Condition #669 — Dump hunter (short)", [
        ("Change over 24 h (ROC 288, %)", c("ROC_288"), ">", k(-10), "not already crashed"),
        ("Change over 9 days (ROC 9, daily, %)", c("ROC_9_1d"), "<", k(-5), "but the daily trend is down"),
        ("Relative volume", c("VOL_REL"), ">", k(3), "explosive volume"),
        ("Close vs open × 0.997", c("close"), "<", lambda r, p, h: r["open"] * 0.997, "a red candle with a real body"),
        ("Close vs previous 48-candle low", c("close"), "<", c("DH_PREV_MIN"), "breaking below the 4-hour low…"),
        ("Previous close vs that low", lambda r, p, h: p["close"], "≥", c("DH_PREV_MIN"), "…on this very candle"),
    ]),
}


def explain_exit(reason: str):
    """Plain-language meaning of an NFI8 / NFI8ExitPlus exit reason (without the tag suffix)."""
    r = reason.split(" (")[0].strip()
    if r == "force_exit":
        return "Closed by hand", "I closed this trade myself (FreqUI or Telegram)."
    if r == "exit_xp_trail":
        return "E1 trailing exit", "NFI8ExitPlus (E1): the price fell back more than the ATR-based trail from the best close since the last entry."
    if r == "exit_xp_lock":
        return "E1 profit lock", "NFI8ExitPlus (E1): the trade had been at least +1 % in profit and fell back to about break-even (+0.3 %)."
    if "stoploss_doom" in r:
        return "Doom stop", "The loss reached the doom-stop limit (40 % of the first entry's margin). NFI8's last line of defence."
    if "stale" in r:
        return "Stale exit", "The trade went nowhere for too long and was closed."
    if r.startswith("exit_profit_") and "_t_" in r:
        band = r.split("_t_")[1].split("_")[0]
        return f"Profit trail (band {band})", (
            "NFI8's own profit trail: it remembers the highest profit since it passed +0.5 % and sells once the "
            f"profit falls back by a margin that depends on the current profit band (band {band}: profit "
            f"{band}–{int(band) + 1} % of the first entry).")
    if "_rpd_" in r:
        n = r.split("_rpd_")[1]
        what = {"1": "RSI (14) extreme", "2": "money flow index extreme", "3": "Williams %R at the very edge of its range",
                "4": "RSI (14) and RSI (3) both extreme", "5": "15-minute RSI (3) extreme"}.get(n, "an extreme short-term reading")
        return "Rapid exit", f"A quick exit while 0.5–9 % in profit, on {what} (rule {n})."
    tail = r.split("_")[-1]
    parts = r.split("_")
    if len(parts) >= 2 and parts[-2] in ("u", "o"):
        where = "below" if parts[-2] == "u" else "above"
        return "Main exit signal", f"NFI8's main exit: in profit, price {where} its 200-candle average and RSI (14) turned down past the level set for this profit band."
    if tail.isdigit() and len(parts) >= 3 and parts[-2].isdigit():
        return "Exit signal", "One of NFI8's exit signals: an RSI extreme combined with price outside its Bollinger band, while in profit."
    return "Exit signal", "An NFI8 exit rule."
