# NFI8 alternative

My own variant of [NostalgiaForInfinityX8](https://github.com/iterativv/NostalgiaForInfinity) (NFI8)
for Hyperliquid futures, running on [Freqtrade Ultimate](https://github.com/titouannwtt/freqtrade-ultimate)
through my own fork [roelbr/freqtrade-ultimate](https://github.com/roelbr/freqtrade-ultimate),
and the log of how it came about. NFI8 itself is not modified: everything goes through its documented
`nfi_parameters`, the Freqtrade config and one subclass.

**Status:** dry-run. Going live is planned in phases (500, then 1 000 USD).

| Start here | |
|---|---|
| [docs/index.md](docs/index.md) | Overview |
| [docs/current-setup.md](docs/current-setup.md) | What runs now and how to deploy it |
| [docs/decisions.md](docs/decisions.md) | Every decision, with date and reason |
| [docs/backtests.md](docs/backtests.md) | All backtests in one register |
| [docs/journal/](docs/journal/index.md) | The story, in dated entries |

## Repository layout

| Path | Contents |
|---|---|
| `strategy/NFI8ExitPlus.py` | The subclass that runs now (NFI8 + profit lock + ATR trailing exit) |
| `strategy/archive/` | Code that was tested and not chosen |
| `configs/` | Exact copies of the live configs, per variant (`variant-e1.json` = now), and the bot's `docker-compose.yml` |
| `backtest/` | Reproducible backtest harness and results of the latest study |
| `docs/` | Documentation; `mkdocs.yml` turns it into a website (GitHub Pages) |

## How this repository is kept

- Every change to the bot gets a row in `docs/decisions.md`, an update of `docs/current-setup.md`
  and, if there was a test, a row in `docs/backtests.md` plus a study in `docs/studies/`.
- Config files are exact copies of what runs, without secrets.
- Numbers in the docs come from the backtest output; raw results (backtest zips, ~270 MB) are kept
  locally, not in git.

## Website

Published at <https://roelbr.github.io/nfi8-alternative/> by the workflow in
`.github/workflows/pages.yml` on every push to `main`. Local preview:

```bash
pip install mkdocs-material
mkdocs serve          # http://127.0.0.1:8000
```

## Disclaimer

A personal research log, not financial advice. NFI8 is © iterativ and contributors under its own
licence; this repository only contains configuration, one subclass and documentation.
