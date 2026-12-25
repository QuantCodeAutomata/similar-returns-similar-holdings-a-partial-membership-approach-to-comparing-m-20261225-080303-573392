"""Development-sample PM fits for every window and number of patterns, cached outside the repository."""

import multiprocessing
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

from src import cohort, config, pm_model, study

DRAW_KEYS = ("lambda", "a", "rho", "tau", "q", "loglik", "chain")


def window_of(name: str) -> tuple[tuple[str, str], str]:
    """(return window, decision date) of a named PM window."""
    for label, window, decision_date in config.PM_WINDOWS:
        if label == name:
            return window, decision_date
    raise KeyError(f"unknown PM window {name!r}")


def development_panel(name: str) -> pd.DataFrame:
    """Centred development returns (funds x months) of window ``name``."""
    window, decision_date = window_of(name)
    return cohort.centre(study.fund_panel(window, decision_date, "development"))


def fit_path(name: str, n_patterns: int) -> Path:
    return config.CACHE_DIR / "pm" / f"{name}_K{n_patterns}.npz"


def fit_one(name: str, n_patterns: int, z: np.ndarray) -> dict:
    """Four chains, label alignment and membership-marginal WAIC for one window and K."""
    offset = 1000 * [label for label, _, _ in config.PM_WINDOWS].index(name)
    chains = [
        pm_model.run_chain(z, n_patterns, config.SEED + offset + 17 * n_patterns + 100_000 * chain)
        for chain in range(config.N_CHAINS)
    ]
    draws = pm_model.align_labels(pm_model.combine_chains(chains))
    score = pm_model.membership_waic(z, draws, n_threads=1)
    path = fit_path(name, n_patterns)
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.stem + ".partial.npz")
    np.savez_compressed(partial, z=z, **draws, **score)
    partial.replace(path)
    return score


def is_cached(name: str, n_patterns: int, z: np.ndarray) -> bool:
    """A stored fit counts only if it was made from the same returns."""
    path = fit_path(name, n_patterns)
    if not path.exists():
        return False
    with np.load(path) as stored:
        return stored["z"].shape == z.shape and np.allclose(stored["z"], z, rtol=0, atol=1e-10)


def load_fit(name: str, n_patterns: int) -> dict:
    """Aligned draws, WAIC terms and the tickers of one fitted window."""
    panel = development_panel(name)
    if not is_cached(name, n_patterns, panel.to_numpy()):
        raise FileNotFoundError(f"no fit for {name} with K={n_patterns}; run `python -m exp.exp2` first")
    with np.load(fit_path(name, n_patterns)) as stored:
        fit = {key: stored[key] for key in DRAW_KEYS}
        fit.update({key: float(stored[key]) for key in ("waic", "lppd", "penalty", "noise_penalty")})
    fit["tickers"] = panel.index
    return fit


def run_grid(tasks: list[tuple[str, int]], workers: int = config.N_THREADS) -> None:
    """Fit every (window, K) task that is not cached, ``workers`` processes at a time."""
    panels = {name: development_panel(name).to_numpy() for name in {name for name, _ in tasks}}
    pending = [(name, k) for name, k in tasks if not is_cached(name, k, panels[name])]
    with ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        futures = {pool.submit(fit_one, name, k, panels[name]): (name, k) for name, k in pending}
        for done, future in enumerate(as_completed(futures), start=1):
            name, k = futures[future]
            print(f"[{done}/{len(pending)}] {name} K={k}: WAIC_m {future.result()['waic']:.1f}", flush=True)


def selected_k(name: str) -> int:
    """K in ``K_GRID`` with the lowest membership-marginal WAIC."""
    scores = {k: load_fit(name, k)["waic"] for k in config.K_GRID}
    return min(scores, key=scores.get)
