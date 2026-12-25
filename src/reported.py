"""Values printed in the paper, written next to the replicated ones in results/."""

SELECTED_K = {"eval_2024": 11, "eval_2025": 8, "fit_2024": 6, "fit_2025": 11}  # paper s. 4.1.1 and s. 5
# Posterior means of the scaled-Dirichlet parameters, paper Appendix B (order of the paper's profiles).
A_HAT = {
    "eval_2024": (0.83, 0.87, 0.68, 0.21, 0.24, 0.52, 0.23, 0.26, 0.30, 0.42, 0.56),
    "eval_2025": (0.78, 0.43, 0.41, 0.78, 0.47, 0.28, 0.24, 0.28),
}
RHO_HAT = {
    "eval_2024": (1.37, 1.39, 1.46, 1.06, 0.95, 0.92, 0.77, 0.93, 1.10, 1.35, 1.00),
    "eval_2025": (2.98, 1.40, 3.71, 3.14, 2.05, 1.35, 1.94, 1.00),
}
