"""Deterministic scenario-level splitting and automated leakage checks."""
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd


def split_scenarios_deterministically(
    scenario_ids: List[str],
    train_ratio: float,
    val_ratio: float,
    seed: int,
) -> Dict[str, List[str]]:
    """Split complete scenario_ids deterministically across train/validation/test."""
    unique_ids = sorted(set(scenario_ids))
    n = len(unique_ids)
    if n < 3:
        raise ValueError("Need at least 3 scenarios for train/validation/test split.")

    rng = np.random.default_rng(seed)
    perm = list(rng.permutation(unique_ids))

    n_train = max(1, int(round(n * train_ratio)))
    n_val = max(1, int(round(n * val_ratio)))
    if n_train + n_val >= n:
        n_train = max(1, n - 2)
        n_val = 1

    return {
        "train": [str(x) for x in perm[:n_train]],
        "validation": [str(x) for x in perm[n_train : n_train + n_val]],
        "test": [str(x) for x in perm[n_train + n_val :]],
    }


def check_split_leakage(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    test_df: pd.DataFrame,
) -> Tuple[bool, List[str]]:
    """Verify zero overlap of scenario_id or simulation_id across train/val/test splits."""
    errors: List[str] = []
    sets_scen = {
        "train": set(train_df["scenario_id"].unique()),
        "validation": set(val_df["scenario_id"].unique()),
        "test": set(test_df["scenario_id"].unique()),
    }
    sets_sim = {
        "train": set(train_df["simulation_id"].unique()),
        "validation": set(val_df["simulation_id"].unique()),
        "test": set(test_df["simulation_id"].unique()),
    }

    for a, b in [("train", "validation"), ("train", "test"), ("validation", "test")]:
        overlap_s = sets_scen[a] & sets_scen[b]
        if overlap_s:
            errors.append(f"Scenario leakage between {a} and {b}: {sorted(overlap_s)}")
        overlap_sim = sets_sim[a] & sets_sim[b]
        if overlap_sim:
            errors.append(f"Simulation leakage between {a} and {b}: {sorted(overlap_sim)}")

    return len(errors) == 0, errors
