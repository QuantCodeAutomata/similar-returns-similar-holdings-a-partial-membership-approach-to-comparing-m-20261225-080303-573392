"""Static figures of the peer experiments."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src import config, holdings, peers, study

LABELS = {
    "pm": "PM", "sharpe": "long-only Sharpe", "signed_sharpe": "signed Sharpe",
    "correlation": "return correlation", "random": "random", "earlier_holdings": "earlier holdings",
}
TOP_CATEGORIES = 6  # holdings categories shown in the case figures (paper Figures 2 and 4)


def finish(figure: plt.Figure, name: str) -> None:
    """Save ``figure`` as a static image in results/ and close it."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    figure.tight_layout()
    figure.savefig(config.RESULTS_DIR / name, dpi=150)
    plt.close(figure)


def accuracy_bars(table: pd.DataFrame, sample: str, name: str) -> None:
    """Replicated (bars) and printed (markers) ordering accuracy by method, measure and quarter."""
    figure, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    methods = ("pm", "sharpe", "signed_sharpe", "correlation")
    position = np.arange(len(config.EVAL_QUARTERS))
    for axis, measure, title in zip(axes, ("group", "stock"), ("size and industry", "exact stocks")):
        for offset, method in enumerate(methods):
            cell = table[(table["measure"] == measure) & (table["method"] == method) & (table["metric"] == "accuracy")]
            cell = cell.set_index("quarter").loc[list(config.EVAL_QUARTERS)]
            x = position + 0.2 * (offset - 1.5)
            axis.bar(x, cell["value"], width=0.2, label=LABELS[method])
            axis.plot(x, cell["paper"], "k_", markersize=12, label="paper" if offset == 0 else None)
        axis.set_xticks(position, config.EVAL_QUARTERS)
        axis.set_ylim(45, 85)
        axis.set_title(f"{sample.replace('_', '-')} sample, {title}")
        axis.set_xlabel("holdings quarter")
    axes[0].set_ylabel("ordering accuracy (%)")
    axes[0].legend(fontsize=8, ncol=2)
    finish(figure, name)


def _category_weights(quarter: str, series: dict[str, list[str]]) -> pd.DataFrame:
    """Size-and-industry weights (categories x series), averaging the funds of each series."""
    snapshot = holdings.snapshots_for_quarter(study.snapshots(), quarter)
    columns = {
        label: pd.concat([snapshot.at[t, "group"] for t in tickers], axis=1).fillna(0.0).mean(axis=1)
        for label, tickers in series.items()
    }
    return pd.DataFrame(columns).fillna(0.0)


def case_figure(period: str, quarter: str, series: dict[str, list[str]], title: str, name: str) -> None:
    """PM weights, long-only Sharpe weights and largest holdings categories of a case (Figures 2 and 4).

    ``series`` maps a legend label to held-out tickers whose values are averaged.
    """
    index = peers.window_returns(period, "held_out").index
    tau = pd.DataFrame(peers.heldout_tau(period).mean(axis=1), index=index)
    weights = peers.style_scores(period, "held_out")["weights"]
    pm = pd.DataFrame({label: tau.loc[tickers].mean() for label, tickers in series.items()})
    pm.index = pm.index + 1
    sharpe = pd.DataFrame({label: weights.loc[tickers].mean() for label, tickers in series.items()})
    categories = _category_weights(quarter, series)
    largest = categories.sum(axis=1).nlargest(TOP_CATEGORIES).index
    shown = categories.loc[largest]
    shown.loc["Remaining categories"] = categories.drop(largest).sum()
    figure, axes = plt.subplots(3, 1, figsize=(10, 11))
    panels = (
        (pm, "PM membership weights", 0), (sharpe, "long-only Sharpe ETF weights", 0),
        (shown, f"holdings by size and industry, {quarter}", 30),
    )
    for axis, (frame, panel, rotation) in zip(axes, panels):
        (100.0 * frame).plot.bar(ax=axis, legend=axis is axes[0], width=0.8)
        axis.set_title(panel)
        axis.set_ylabel("weight (%)")
        axis.tick_params(axis="x", labelrotation=rotation, labelsize=8)
    axes[0].set_xlabel("latent return pattern")
    axes[0].legend(fontsize=8)
    figure.suptitle(title)
    finish(figure, name)
