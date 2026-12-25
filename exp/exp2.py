"""Experiment 2: PM model on development-fund returns, K chosen by membership-marginal WAIC."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, fits, reported


def waic_table() -> pd.DataFrame:
    """WAIC_m of every window and K, with the replicated and the paper's selection."""
    rows = []
    for name, window, _ in config.PM_WINDOWS:
        panel = fits.development_panel(name)
        chosen = fits.selected_k(name)
        for k in config.K_GRID:
            fit = fits.load_fit(name, k)
            chain_loglik = [fit["loglik"][fit["chain"] == c].mean() for c in np.unique(fit["chain"])]
            rows.append({
                "window": name, "first_month": window[0], "last_month": window[1], "months": panel.shape[1],
                "funds": panel.shape[0], "K": k, "waic_m": fit["waic"], "lppd": fit["lppd"],
                "penalty": fit["penalty"], "noise_penalty": fit["noise_penalty"],
                "chain_loglik_range": max(chain_loglik) - min(chain_loglik),
                "selected": k == chosen, "paper_selected": k == reported.SELECTED_K[name],
            })
    return pd.DataFrame(rows)


def posterior_means() -> pd.DataFrame:
    """Posterior means of a, rho and the mean development weight of every profile at the selected K."""
    rows = []
    for name, _, _ in config.PM_WINDOWS:
        k = fits.selected_k(name)
        fit = fits.load_fit(name, k)
        for pattern in range(k):
            rows.append({
                "window": name, "K": k, "pattern": pattern + 1,
                "a_hat": fit["a"][:, pattern].mean(), "rho_hat": fit["rho"][:, pattern].mean(),
                "mean_development_weight": fit["tau"][:, :, pattern].mean(),
            })
    return pd.DataFrame(rows)


def appendix_comparison() -> pd.DataFrame:
    """Sorted a_hat and rho_hat at the paper's K against Appendix B (profile labels are arbitrary)."""
    rows = []
    for name, paper_a in reported.A_HAT.items():
        k = reported.SELECTED_K[name]
        fit = fits.load_fit(name, k)
        columns = {
            "a_hat": np.sort(fit["a"].mean(axis=0)), "paper_a_hat": np.sort(paper_a),
            "rho_hat": np.sort(fit["rho"].mean(axis=0)), "paper_rho_hat": np.sort(reported.RHO_HAT[name]),
        }
        for rank in range(k):
            values = {c: v[rank] for c, v in columns.items()}
            rows.append({
                "window": name, "K": k, "rank": rank + 1, **values,
                "a_verdict": reported.verdict(values["a_hat"], values["paper_a_hat"]),
                "rho_verdict": reported.verdict(values["rho_hat"], values["paper_rho_hat"]),
            })
    return pd.DataFrame(rows)


def plot_waic(table: pd.DataFrame) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
    for axis, (name, group) in zip(axes.flat, table.groupby("window", sort=False)):
        axis.plot(group["K"], group["waic_m"], marker="o", label="WAIC_m")
        axis.axvline(group.loc[group["selected"], "K"].iloc[0], color="C1", label="selected K")
        axis.axvline(reported.SELECTED_K[name], color="C2", linestyle="--", label="paper K")
        axis.set_title(f"{name}: {group['first_month'].iloc[0]} to {group['last_month'].iloc[0]}")
        axis.set_xlabel("K")
        axis.set_ylabel("WAIC_m")
        axis.legend()
    figure.tight_layout()
    figure.savefig(config.RESULTS_DIR / "exp2_waic.png", dpi=150)
    plt.close(figure)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    # The paper's selected K of each window is fitted first.
    priority = [(name, reported.SELECTED_K[name]) for name, _, _ in config.PM_WINDOWS]
    grid = [(name, k) for name, _, _ in config.PM_WINDOWS for k in config.K_GRID]
    fits.run_grid(priority + [task for task in grid if task not in priority])
    table = waic_table()
    table.to_csv(config.RESULTS_DIR / "exp2_waic.csv", index=False, float_format="%.3f")
    posterior_means().to_csv(config.RESULTS_DIR / "exp2_posterior_means.csv", index=False, float_format="%.4f")
    appendix_comparison().to_csv(config.RESULTS_DIR / "exp2_appendix_b.csv", index=False, float_format="%.3f")
    plot_waic(table)
    print(table[table["selected"]][["window", "K", "funds", "months", "waic_m"]].to_string(index=False))


if __name__ == "__main__":
    main()
