"""Experiment 5: peer-ranking accuracy in the development sample (paper s. 3.2, s. 4.1; Tables 4 and 5)."""

import argparse

import pandas as pd


from src import plots, reported, tables


def claims(table: pd.DataFrame) -> pd.DataFrame:
    """The qualitative results of s. 4.1.3."""
    rows = []
    for metric in ("accuracy", "spearman"):
        rows += tables.claim_rows(table, metric, "pm", f"PM has the highest {metric}")
    rows += tables.claim_rows(table, "top3", "correlation", "return correlation leads the top-3 shortlists")
    rows += tables.claim_rows(table, "top5", "pm", "PM leads the top-5 shortlists")
    rows += tables.claim_rows(table, "top10", "pm", "PM leads the top-10 shortlists")
    return pd.DataFrame(rows)


def main() -> None:
    argparse.ArgumentParser(description=__doc__).parse_args()
    ranking_results = tables.ranking_table("development")
    assert len(ranking_results) == len(reported.COLUMNS) * len(tables.RETURN_METHODS) * len(tables.RANKING_METRICS)
    tables.save({
        "exp5_ranking": ranking_results,
        "exp5_tie_robustness": tables.tie_robustness_table("development"),
        "exp5_claims": claims(ranking_results),
        "exp5_pm_k_sensitivity": tables.pm_k_sensitivity("development"),
    })
    plots.accuracy_bars(ranking_results, "development", "exp5_accuracy.png")


if __name__ == "__main__":
    main()
