# Similar Returns, Similar Holdings? A Partial Membership Approach to Comparing Mutual Funds

Replication of Sonya Lakhani and Jared N. Lakhani, *Similar Returns, Similar Holdings?
A Partial Membership Approach to Comparing Mutual Funds*, arXiv:2612.41277 (2026).

The paper asks whether funds with similar monthly returns also hold similar stocks. It
compares a scaled-Dirichlet partial membership (PM) model of fund returns with Sharpe
returns-based style analysis and return correlation, and checks each against the
holdings that funds report later in SEC Form N-PORT.

## What is implemented

| Script | Content | Paper reference |
|---|---|---|
| `exp/exp1.py` | Fund sample, return windows, benchmark returns, later holdings overlap | s. 3.1, s. 3.5, Tables 1-3, 19 |
| `exp/exp2.py` | PM model on development funds, K chosen by membership-marginal WAIC | s. 1-2, s. 4.1.1, Appendix B |
| `exp/exp3.py` | Long-only and signed Sharpe style weights of all study funds | s. 1.3, s. 3.3 |
| `exp/exp4.py` | Held-out membership weights and PM similarity scores | s. 3.4 |
| `exp/exp5.py` | Peer-ranking accuracy, development sample | s. 4.1, Tables 4-5 |
| `exp/exp6.py` | Peer-ranking accuracy, held-out sample; disagreements; earlier holdings | s. 4.1.4 |
| `exp/exp7.py` | Later overlap of the least-similar peer | s. 4.2, Tables 9-11, Figures 3-4 |
| `exp/exp8.py` | OLS forecasts of the amount of later overlap | s. 5, Tables 12-17, Figure 5 |
| `exp/exp9.py` | Spline-ridge forecasts and sensitivity checks | Appendix E |
| `exp/exp10.py` | Concentration of two-fund portfolios | Appendix D, Tables 20-22 |

Results and the comparison with the paper are in [`results/RESULTS.md`](results/RESULTS.md).

## Data

| Data | Source |
|---|---|
| Fund roster (June 2022) | SEC investment company series and class list |
| Fund monthly total returns and holdings | SEC Form N-PORT quarterly data sets |
| 20 benchmark ETF monthly returns | SEC Form N-PORT monthly total returns (default), or QuantX Dataloader adjusted closes (`ETF_RETURN_SOURCE` in `src/config.py`) |
| Company SIC codes | Massive reference data and SEC EDGAR |
| Fama-French 49 industry definitions | Kenneth R. French Data Library |

The paper takes ETF prices from Yahoo Finance; see "Deviations from the paper" in
`results/RESULTS.md`. Downloads are cached under the system temporary directory
(`/tmp/qca_cache`), never in the repository.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in the two keys
```

Python 3.12 is used. The SEC data needs no key; `MASSIVE_API_KEY` is needed for the
industry labels and `DATALOADER_API_KEY` for the market-data tests.

## Run

```bash
python -m pytest                      # all tests
python -m pytest -m "not market_data" # tests without downloads
python -m exp.exp1                    # then exp2 ... exp10, in order
bash reproduce.sh                     # tests and all experiments
```

Experiments run in order the first time: `exp1` downloads the SEC data, `exp2` fits
the models that the later scripts read from the cache, and `exp4` draws the held-out
membership weights used by the ranking, selection and forecasting scripts. On 4 CPU
cores `exp2` (56 fits of 4 chains each) takes about 1.5 hours and `exp4` about
17 minutes; the first `exp1` run also downloads several gigabytes of SEC data sets.
Peak memory stays well below 8 GB.

## Layout

```
data/data_loader.py  all downloads (SEC, French library, Massive, Dataloader)
src/                 model, style analysis, ranking, forecasting and table code
src/config.py        every experiment parameter
exp/                 one script per experiment
tests/               unit tests and tests on a small slice of real data
results/             summary tables, figures and RESULTS.md
```
