# Guide for coding agents and contributors

Replication of Lakhani and Lakhani (2026), *Similar Returns, Similar Holdings? A Partial
Membership Approach to Comparing Mutual Funds* (arXiv:2612.41277): a scaled-Dirichlet
partial membership model of monthly fund returns, compared with Sharpe style analysis
and return correlation on peer ranking, peer selection and forecasts of holdings overlap.

## Layout

- `data/data_loader.py`: the only place that downloads data.
- `src/`: flat library modules; every parameter is in `src/config.py`.
- `exp/exp1.py` ... `exp/exp10.py`: one script per experiment.
- `tests/`: all pytest tests.
- `results/`: summary tables, figures and `RESULTS.md`.

## Commands

```bash
pip install -r requirements.txt
python -m pytest                       # all tests
python -m pytest -m "not market_data"  # tests without downloads
python -m exp.exp1                     # then exp2 ... exp10
bash reproduce.sh                      # tests and all experiments
```

The experiment commands run the full paper configuration.

## Conventions

- Parameters live only in `src/config.py`, each with its meaning and paper reference.
- Data is loaded only through `data/data_loader.py`; caches go to `/tmp/qca_cache`.
- No downloaded data and no date-indexed series in the repository; `results/` holds
  aggregate tables and `.png` figures only.
- API keys (`DATALOADER_API_KEY`, `MASSIVE_API_KEY`) live only in an uncommitted `.env`.
- Unit tests use synthetic inputs; tests that need downloads are marked `market_data`.
- After a rerun the experiment commands overwrite the files in `results/`; the numbers
  and verdicts in `results/RESULTS.md` must then be checked against the new files and
  updated by hand.
