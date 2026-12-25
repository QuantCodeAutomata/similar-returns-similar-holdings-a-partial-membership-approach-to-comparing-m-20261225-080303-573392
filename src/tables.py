"""Result tables of the peer experiments (paper s. 4 and Appendix D), next to the paper's values.

Every table has one row per sample, holdings measure, quarter, method and metric.
"""

import numpy as np
import pandas as pd

from src import config, fits, peers, ranking, reported

RANKING_METRICS = ("accuracy", "spearman", *(f"top{x}" for x in config.TOP_X))
RETURN_METHODS = ("pm", "sharpe", "signed_sharpe", "correlation", "random")


def save(outputs: dict[str, pd.DataFrame]) -> None:
    """Write each table to results/<name>.csv and print it."""
    config.RESULTS_DIR.mkdir(exist_ok=True)
    for name, table in outputs.items():
        table.to_csv(config.RESULTS_DIR / f"{name}.csv", index=False, float_format="%.6g")
        print(f"\n{name}\n{table.to_string(index=False)}")


def cells():
    """Yield (measure, quarter, PM window) in the column order of the paper's tables."""
    for measure, quarter in reported.COLUMNS:
        yield measure, quarter, dict(config.EVALUATIONS)[quarter]


def row(sample: str, measure: str, quarter: str, method: str, metric: str, value: float,
        paper: float | None, **extra) -> dict:
    """One comparison row with its verdict (empty when the paper prints no value)."""
    return {
        "sample": sample, "measure": measure, "quarter": quarter, "method": method, "metric": metric,
        "value": value, "paper": paper, "verdict": "" if paper is None else reported.verdict(value, paper), **extra,
    }


def later_array(period: str, quarter: str, measure: str, sample: str) -> np.ndarray:
    return peers.later_overlap(period, quarter, measure, sample).to_numpy()


def earlier_inputs(period: str, quarter: str, measure: str) -> tuple[np.ndarray, np.ndarray]:
    """(earlier-report overlap used as a score, later overlap) on held-out pairs having both."""
    earlier = peers.earlier_overlap(period, measure, "held_out").to_numpy()
    later = later_array(period, quarter, measure, "held_out")
    both = ~np.isnan(earlier) & ~np.isnan(later)
    return np.where(both, earlier, np.nan), np.where(both, later, np.nan)


def ranking_table(sample: str) -> pd.DataFrame:
    """Accuracy, Spearman correlation and top-x overlap of the five methods (Tables 4-7)."""
    rows = []
    for measure, quarter, period in cells():
        overlap = later_array(period, quarter, measure, sample)
        funds, pairs = ranking.eligible_counts(overlap)
        position = reported.column(measure, quarter)
        for method, scores in peers.ranking_scores(period, sample).items():
            result = ranking.evaluate_ranking(scores, overlap)
            for metric in RANKING_METRICS:
                rows.append(row(
                    sample, measure, quarter, method, metric, result[metric],
                    reported.RANKING[sample][method][metric][position], funds=funds, pairs=pairs,
                ))
    return apply_rankings(pd.DataFrame(rows))


def tie_robustness_table(sample: str) -> pd.DataFrame:
    """PM and long-only Sharpe accuracy without comparisons either method ties (s. 4.1.2)."""
    rows = []
    for measure, quarter, period in cells():
        overlap = later_array(period, quarter, measure, sample)
        scores = peers.ranking_scores(period, sample)
        ties = (scores["pm"], scores["sharpe"])
        for method in ("pm", "sharpe"):
            rows.append(row(
                sample, measure, quarter, method, "accuracy_without_ties",
                ranking.pairwise_accuracy(scores[method], overlap, drop_ties_in=ties), None,
            ))
    return pd.DataFrame(rows)


def pm_k_sensitivity(sample: str) -> pd.DataFrame:
    """PM ranking and selection results at the selected K and at the paper's K (s. 4.1.1)."""
    rows = []
    for measure, quarter, period in cells():
        overlap = later_array(period, quarter, measure, sample)
        position = reported.column(measure, quarter)
        for source, k in (("selected", fits.selected_k(period)), ("paper", reported.SELECTED_K[period])):
            scores = peers.pm_scores(period, sample, k).to_numpy()
            values = ranking.evaluate_ranking(scores, overlap)
            values["least_similar_overlap"] = selected_overlap(scores, overlap)
            for metric in (*RANKING_METRICS, "least_similar_overlap"):
                paper = (reported.LEAST_SIMILAR[sample]["pm"] if metric == "least_similar_overlap"
                         else reported.RANKING[sample]["pm"][metric])[position]
                rows.append(row(sample, measure, quarter, "pm", metric, values[metric], paper, K=k, K_source=source))
    return pd.DataFrame(rows)


def earlier_ranking_table() -> pd.DataFrame:
    """Ranking by previously public holdings against the return methods on the same pairs (Table 8)."""
    rows = []
    for measure, quarter, period in cells():
        earlier, later = earlier_inputs(period, quarter, measure)
        funds, pairs = ranking.eligible_counts(later)
        position = reported.column(measure, quarter)
        # Ineligible entries of the earlier-overlap score are never read by the metrics.
        methods = {"earlier_holdings": np.nan_to_num(earlier), **peers.ranking_scores(period, "held_out")}
        for method, scores in methods.items():
            result = ranking.evaluate_ranking(scores, later)
            for metric in RANKING_METRICS:
                paper = reported.EARLIER_RANKING[metric][position] if method == "earlier_holdings" else None
                rows.append(row("held_out", measure, quarter, method, metric, result[metric], paper,
                                funds=funds, pairs=pairs))
    return pd.DataFrame(rows)


def selected_overlap(scores: np.ndarray, overlap: np.ndarray) -> float:
    """Eq. 8: mean later overlap (percent) of the lowest-ranked peers, equal weight per focal fund."""
    return 100.0 * float(ranking.selected_means(ranking.least_similar(scores, overlap), overlap).mean())


def selection_table(sample: str) -> pd.DataFrame:
    """Later overlap of the least-similar peer selected by each method (Tables 9 and 10)."""
    rows = []
    for measure, quarter, period in cells():
        overlap = later_array(period, quarter, measure, sample)
        funds, pairs = ranking.eligible_counts(overlap)
        position = reported.column(measure, quarter)
        for method, scores in peers.ranking_scores(period, sample).items():
            rows.append(row(
                sample, measure, quarter, method, "least_similar_overlap", selected_overlap(scores, overlap),
                reported.LEAST_SIMILAR[sample][method][position], funds=funds, pairs=pairs,
            ))
    return apply_rankings(pd.DataFrame(rows), lowest=True)


def earlier_selection_table() -> pd.DataFrame:
    """Selection with previously public holdings against the return methods on the same pairs (Table 11)."""
    rows = []
    for measure, quarter, period in cells():
        earlier, later = earlier_inputs(period, quarter, measure)
        funds, pairs = ranking.eligible_counts(later)
        position = reported.column(measure, quarter)
        methods = {"earlier_holdings": np.nan_to_num(earlier), **peers.ranking_scores(period, "held_out")}
        paper = {"earlier_holdings": reported.EARLIER_SELECTION["earlier"], "pm": reported.EARLIER_SELECTION["pm"]}
        for method, scores in methods.items():
            rows.append(row(
                "held_out", measure, quarter, method, "least_similar_overlap", selected_overlap(scores, later),
                paper[method][position] if method in paper else None, funds=funds, pairs=pairs,
            ))
    return pd.DataFrame(rows)


def _concentration_rows(sample: str, measure: str, quarter: str, method: str, selection: dict,
                        weights: np.ndarray, paper_of) -> list[dict]:
    """Concentration of the focal fund with its selected peers at every allocation, and of the peers alone."""
    rows = []
    for omega in config.ALLOCATIONS:
        value = float(ranking.selected_means(selection, ranking.concentration(weights, omega)).mean())
        rows.append(row(sample, measure, quarter, method, f"focal_share_{omega:.2f}", value, paper_of(omega)))
    peer_alone = float(ranking.selected_means(selection, ranking.concentration(weights, 0.0)).mean())
    rows.append(row(sample, measure, quarter, method, "selected_peer_alone", peer_alone, None))
    return rows


def concentration_table(sample: str) -> pd.DataFrame:
    """Herfindahl concentration of two-fund portfolios with the least-similar peer (Tables 20 and 21)."""
    rows = []
    for measure, quarter, period in cells():
        overlap = later_array(period, quarter, measure, sample)
        weights = peers.holdings_weights(period, quarter, measure, sample)
        position = reported.column(measure, quarter)
        for method, scores in peers.ranking_scores(period, sample).items():
            rows.extend(_concentration_rows(
                sample, measure, quarter, method, ranking.least_similar(scores, overlap), weights,
                lambda omega: reported.CONCENTRATION[sample][omega][method][position],
            ))
    return apply_rankings(pd.DataFrame(rows), lowest=True)


def earlier_concentration_table() -> pd.DataFrame:
    """Concentration when peers are chosen from previously public holdings (Table 22)."""
    rows = []
    for measure, quarter, period in cells():
        earlier, later = earlier_inputs(period, quarter, measure)
        weights = peers.holdings_weights(period, quarter, measure, "held_out")
        position = reported.column(measure, quarter)
        methods = {"earlier_holdings": np.nan_to_num(earlier), **peers.ranking_scores(period, "held_out")}
        for method, scores in methods.items():
            paper_of = (lambda omega: reported.EARLIER_CONCENTRATION[omega][position]) \
                if method == "earlier_holdings" else (lambda omega: None)
            rows.extend(_concentration_rows(
                "held_out", measure, quarter, method, ranking.least_similar(scores, later), weights, paper_of,
            ))
    return pd.DataFrame(rows)


def paper_rankings(table: pd.DataFrame, lowest: bool = False) -> pd.DataFrame:
    """Per cell printed in the paper, whether the paper's best method is also the best one here.

    ``table`` has the columns measure, quarter, metric, method, value and paper; ``lowest`` marks
    outcomes where a smaller value is better. Cells without a paper value for every method are skipped.
    """
    sign = -1.0 if lowest else 1.0
    rows = []
    for (measure, quarter, metric), cell in table.groupby(["measure", "quarter", "metric"], sort=False):
        if cell["paper"].isna().any():
            continue
        values, paper = sign * cell.set_index("method")["value"], sign * cell.set_index("method")["paper"]
        paper_leaders = paper.index[paper == paper.max()]
        rows.append({
            "measure": measure, "quarter": quarter, "metric": metric, "paper_leader": "/".join(paper_leaders),
            "leader": values.idxmax(), "holds": bool(values[paper_leaders].max() >= values.max()),
        })
    return pd.DataFrame(rows)


def apply_rankings(table: pd.DataFrame, lowest: bool = False) -> pd.DataFrame:
    """Mark the paper's leading method as not reproduced in every cell where it does not lead here."""
    table = table.copy()
    rankings = paper_rankings(table, lowest)
    for cell in rankings[~rankings["holds"]].itertuples():
        failed = (
            (table["measure"] == cell.measure) & (table["quarter"] == cell.quarter)
            & (table["metric"] == cell.metric) & table["method"].isin(cell.paper_leader.split("/"))
        )
        table.loc[failed, "verdict"] = "not reproduced"
    return table
