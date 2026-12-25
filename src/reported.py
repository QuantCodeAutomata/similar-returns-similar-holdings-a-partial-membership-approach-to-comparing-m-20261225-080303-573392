"""Values printed in the paper, written next to the replicated ones in results/.

Six-value tuples follow the column order of the paper's tables: size-and-industry
2025 Q1, 2025 Q2, 2026 Q1, then exact stocks for the same quarters (``COLUMNS``).
"""

COLUMNS = tuple((measure, quarter) for measure in ("group", "stock") for quarter in ("2025Q1", "2025Q2", "2026Q1"))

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

# Eligible funds and pairs (Tables 4, 6 and 11), (development | held_out) x COLUMNS.
FUNDS = {"development": (138, 138, 136, 144, 142, 140), "held_out": (155, 154, 141, 164, 161, 147)}
PAIRS = {"development": (3299, 3265, 3157, 3394, 3293, 3221), "held_out": (3681, 3290, 2917, 4128, 3623, 3163)}
EARLIER_FUNDS = (154, 152, 139, 164, 161, 147)
EARLIER_PAIRS = (3643, 3219, 2840, 4128, 3623, 3163)

# Tables 4-7: ranking accuracy (%), Spearman correlation and top-x overlap (%).
RANKING = {
    "development": {  # Tables 4 and 5
        "pm": {
            "accuracy": (73.06, 72.74, 76.90, 71.49, 71.33, 74.46),
            "spearman": (0.615, 0.607, 0.698, 0.540, 0.537, 0.610),
            "top3": (53.47, 53.06, 53.28, 22.48, 22.54, 23.77),
            "top5": (50.08, 49.84, 50.73, 20.40, 20.56, 21.89),
            "top10": (44.84, 44.61, 45.89, 17.05, 17.04, 18.78),
        },
        "sharpe": {
            "accuracy": (68.99, 68.72, 71.35, 68.30, 68.01, 71.48),
            "spearman": (0.523, 0.518, 0.582, 0.470, 0.465, 0.552),
            "top3": (52.04, 51.85, 53.23, 21.83, 21.96, 23.39),
            "top5": (48.91, 48.64, 50.10, 19.68, 19.81, 21.36),
            "top10": (43.74, 43.55, 45.18, 16.60, 16.60, 18.67),
        },
        "signed_sharpe": {
            "accuracy": (57.63, 57.36, 58.48, 58.54, 58.09, 60.27),
            "spearman": (0.219, 0.213, 0.241, 0.222, 0.213, 0.275),
            "top3": (42.31, 41.99, 44.03, 16.57, 16.76, 19.27),
            "top5": (39.60, 39.39, 39.95, 14.54, 14.64, 16.62),
            "top10": (34.64, 34.53, 35.85, 12.00, 12.09, 14.42),
        },
        "correlation": {
            "accuracy": (68.53, 67.89, 69.63, 67.35, 67.17, 68.32),
            "spearman": (0.495, 0.481, 0.519, 0.429, 0.426, 0.451),
            "top3": (53.78, 53.27, 54.48, 22.81, 22.98, 24.46),
            "top5": (49.93, 49.44, 50.36, 20.34, 20.46, 21.96),
            "top10": (43.94, 43.58, 44.42, 16.67, 16.64, 18.01),
        },
        "random": {
            "accuracy": (50.0,) * 6,
            "spearman": (0.0,) * 6,
            "top3": (25.91, 25.82, 25.92, 7.52, 7.55, 8.06),
            "top5": (25.91, 25.82, 25.92, 7.52, 7.55, 8.06),
            "top10": (25.91, 25.82, 25.92, 7.52, 7.55, 8.06),
        },
    },
    "held_out": {  # Tables 6 and 7
        "pm": {
            "accuracy": (69.00, 68.43, 71.42, 67.22, 66.66, 69.96),
            "spearman": (0.506, 0.489, 0.562, 0.453, 0.435, 0.504),
            "top3": (52.24, 49.96, 48.40, 20.60, 20.30, 21.31),
            "top5": (49.83, 47.19, 45.96, 19.15, 18.80, 19.53),
            "top10": (43.92, 41.28, 40.39, 16.09, 15.58, 16.32),
        },
        "sharpe": {
            "accuracy": (64.38, 63.73, 65.95, 62.69, 62.37, 65.10),
            "spearman": (0.399, 0.378, 0.430, 0.343, 0.332, 0.397),
            "top3": (51.11, 48.12, 46.44, 19.82, 19.11, 19.94),
            "top5": (47.55, 44.91, 43.64, 17.61, 17.23, 18.58),
            "top10": (41.63, 38.92, 38.25, 14.65, 14.32, 14.96),
        },
        "signed_sharpe": {
            "accuracy": (56.02, 55.99, 54.39, 55.39, 55.96, 55.23),
            "spearman": (0.177, 0.170, 0.126, 0.150, 0.162, 0.142),
            "top3": (40.89, 38.06, 36.05, 14.77, 14.45, 14.18),
            "top5": (37.85, 35.97, 34.55, 13.48, 13.36, 13.44),
            "top10": (34.00, 32.72, 31.51, 11.48, 11.45, 11.64),
        },
        "correlation": {
            "accuracy": (64.96, 64.61, 62.32, 63.22, 62.85, 62.50),
            "spearman": (0.391, 0.379, 0.320, 0.342, 0.328, 0.315),
            "top3": (53.05, 50.41, 49.22, 20.84, 20.25, 20.67),
            "top5": (49.39, 46.37, 45.46, 18.77, 18.07, 18.71),
            "top10": (42.91, 40.11, 37.67, 15.49, 14.92, 14.91),
        },
        "random": {
            "accuracy": (50.0,) * 6,
            "spearman": (0.0,) * 6,
            "top3": (26.37, 26.10, 25.65, 7.34, 7.79, 7.96),
            "top5": (26.37, 26.10, 25.65, 7.34, 7.79, 7.96),
            "top10": (26.37, 26.10, 25.65, 7.34, 7.79, 7.96),
        },
    },
}
# Table 8, Panel A: ranking by previously public holdings (held-out).
EARLIER_RANKING = {
    "accuracy": (93.61, 92.07, 92.67, 88.60, 87.55, 88.49),
    "spearman": (0.967, 0.947, 0.950, 0.869, 0.858, 0.863),
    "top3": (61.76, 59.29, 58.91, 27.12, 26.40, 26.33),
    "top5": (59.26, 56.38, 55.99, 25.07, 24.28, 24.37),
    "top10": (52.99, 50.11, 49.04, 20.94, 20.42, 20.26),
}
# Tables 9 and 10: later overlap (%) with the lowest-ranked peer.
LEAST_SIMILAR = {
    "development": {
        "pm": (9.61, 9.71, 10.20, 1.79, 1.86, 1.61),
        "sharpe": (14.97, 14.85, 13.22, 2.90, 3.05, 2.09),
        "signed_sharpe": (26.19, 27.02, 26.67, 10.16, 10.15, 10.09),
        "correlation": (20.89, 21.70, 21.77, 5.28, 5.17, 7.34),
        "random": (25.91, 25.82, 25.92, 7.52, 7.55, 8.06),
    },
    "held_out": {
        "pm": (13.67, 13.88, 9.76, 2.95, 3.25, 1.61),
        "sharpe": (18.40, 17.03, 14.13, 4.00, 4.41, 3.26),
        "signed_sharpe": (21.99, 20.90, 19.26, 4.20, 4.09, 3.28),
        "correlation": (21.85, 21.12, 25.36, 4.41, 4.68, 6.45),
        "random": (26.37, 26.10, 25.65, 7.25, 7.69, 7.85),
    },
}
# Table 11: selection with previously public holdings and PM on the same pairs.
EARLIER_SELECTION = {"earlier": (2.28, 2.86, 2.69, 0.17, 0.21, 0.17), "pm": (13.68, 14.07, 9.88, 2.95, 3.25, 1.61)}

# Tables 20 and 21: Herfindahl concentration, {sample: {omega: {method: COLUMNS}}}.
CONCENTRATION = {
    "development": {
        0.25: {"pm": (0.1282, 0.1328, 0.1132, 0.0254, 0.0263, 0.0246),
               "sharpe": (0.0903, 0.0932, 0.0974, 0.0209, 0.0221, 0.0208),
               "signed_sharpe": (0.0707, 0.0657, 0.0651, 0.0210, 0.0201, 0.0220),
               "correlation": (0.0581, 0.0549, 0.0815, 0.0164, 0.0159, 0.0223),
               "random": (0.0663, 0.0666, 0.0672, 0.0175, 0.0176, 0.0184)},
        0.50: {"pm": (0.0813, 0.0838, 0.0743, 0.0173, 0.0178, 0.0172),
               "sharpe": (0.0652, 0.0667, 0.0680, 0.0155, 0.0161, 0.0156),
               "signed_sharpe": (0.0611, 0.0584, 0.0590, 0.0171, 0.0166, 0.0179),
               "correlation": (0.0514, 0.0500, 0.0639, 0.0136, 0.0134, 0.0173),
               "random": (0.0578, 0.0580, 0.0585, 0.0147, 0.0148, 0.0155)},
        0.75: {"pm": (0.0690, 0.0701, 0.0674, 0.0175, 0.0177, 0.0180),
               "sharpe": (0.0655, 0.0662, 0.0663, 0.0172, 0.0174, 0.0177),
               "signed_sharpe": (0.0679, 0.0671, 0.0681, 0.0187, 0.0186, 0.0196),
               "correlation": (0.0625, 0.0622, 0.0675, 0.0167, 0.0168, 0.0189),
               "random": (0.0661, 0.0663, 0.0669, 0.0174, 0.0175, 0.0184)},
    },
    "held_out": {
        0.25: {"pm": (0.1238, 0.1280, 0.0944, 0.0250, 0.0260, 0.0352),
               "sharpe": (0.0928, 0.1071, 0.1018, 0.0280, 0.0293, 0.0404),
               "signed_sharpe": (0.0562, 0.0543, 0.0519, 0.0170, 0.0180, 0.0140),
               "correlation": (0.0517, 0.0549, 0.0495, 0.0122, 0.0132, 0.0216),
               "random": (0.0665, 0.0680, 0.0658, 0.0199, 0.0212, 0.0224)},
        0.50: {"pm": (0.0817, 0.0845, 0.0650, 0.0182, 0.0191, 0.0233),
               "sharpe": (0.0684, 0.0756, 0.0709, 0.0199, 0.0211, 0.0263),
               "signed_sharpe": (0.0505, 0.0498, 0.0478, 0.0148, 0.0157, 0.0141),
               "correlation": (0.0484, 0.0505, 0.0484, 0.0125, 0.0134, 0.0178),
               "random": (0.0581, 0.0596, 0.0574, 0.0166, 0.0177, 0.0188)},
        0.75: {"pm": (0.0708, 0.0731, 0.0637, 0.0198, 0.0210, 0.0228),
               "sharpe": (0.0679, 0.0711, 0.0672, 0.0206, 0.0218, 0.0240),
               "signed_sharpe": (0.0622, 0.0629, 0.0607, 0.0191, 0.0201, 0.0206),
               "correlation": (0.0615, 0.0634, 0.0621, 0.0183, 0.0195, 0.0218),
               "random": (0.0663, 0.0681, 0.0657, 0.0199, 0.0211, 0.0225)},
    },
}
# Table 22, Panel A: concentration of portfolios selected with previously public holdings.
EARLIER_CONCENTRATION = {
    0.25: (0.1301, 0.1380, 0.1285, 0.0305, 0.0328, 0.0323),
    0.50: (0.0797, 0.0837, 0.0789, 0.0202, 0.0216, 0.0219),
    0.75: (0.0669, 0.0683, 0.0663, 0.0200, 0.0212, 0.0223),
}

# Tables 14-16 (OLS) and 23-25 (spline-ridge): RMSE in percentage points, {method: {group: {model: COLUMNS}}}.
# s. 5: funds with complete returns in the fitting window, funds and pairs in the regression
FITTING = {"fit_2024": (148, 60, 1592), "fit_2025": (147, 50, 1097)}
FORECAST_PAIRS = {
    "same_pairs": (1543, 1495, 1050, 1543, 1495, 1050),
    "other_funds": (1652, 1668, 1617, 1747, 1696, 1681),
    "held_out": (3681, 3290, 2917, 4128, 3623, 3163),
}
_MEAN = {
    "same_pairs": (19.93, 20.10, 19.22, 10.78, 11.20, 10.55),
    "other_funds": (21.03, 20.94, 21.76, 14.26, 14.18, 15.40),
    "held_out": (20.03, 20.34, 20.58, 11.40, 12.12, 12.34),
}
FORECAST_RMSE = {
    "ols": {
        "same_pairs": {
            "mean": _MEAN["same_pairs"],
            "sharpe_only": (16.10, 16.34, 15.39, 9.66, 10.11, 9.28),
            "correlation_only": (19.54, 19.90, 18.65, 10.74, 11.18, 10.48),
            "pm_only": (17.02, 17.32, 15.08, 10.05, 10.50, 9.41),
            "conventional": (15.86, 16.12, 15.78, 9.84, 10.29, 9.25),
            "conventional_pm": (15.59, 15.86, 14.62, 9.74, 10.22, 8.92),
        },
        "other_funds": {
            "mean": _MEAN["other_funds"],
            "sharpe_only": (16.81, 16.78, 15.99, 13.03, 12.94, 13.41),
            "correlation_only": (20.55, 20.48, 21.07, 14.21, 14.12, 15.25),
            "pm_only": (17.71, 17.67, 15.49, 13.22, 13.12, 13.58),
            "conventional": (16.69, 16.68, 15.91, 13.08, 12.99, 13.22),
            "conventional_pm": (16.33, 16.31, 13.85, 12.95, 12.86, 12.83),
        },
        "held_out": {
            "mean": _MEAN["held_out"],
            "sharpe_only": (18.08, 18.67, 17.72, 10.78, 11.54, 11.30),
            "correlation_only": (22.68, 23.30, 20.37, 11.74, 12.54, 12.27),
            "pm_only": (17.79, 18.23, 17.37, 10.63, 11.32, 11.10),
            "conventional": (19.90, 20.71, 17.75, 10.84, 11.60, 11.22),
            "conventional_pm": (18.90, 19.93, 16.39, 10.48, 11.18, 10.81),
        },
    },
    "spline_ridge": {
        "same_pairs": {
            "mean": _MEAN["same_pairs"],
            "sharpe_only": (16.14, 16.35, 14.93, 9.65, 10.09, 9.09),
            "correlation_only": (17.72, 18.13, 17.00, 10.14, 10.59, 10.23),
            "pm_only": (15.79, 16.15, 14.81, 9.64, 10.12, 9.12),
            "conventional": (15.79, 16.15, 16.15, 9.87, 10.32, 8.92),
            "conventional_pm": (16.10, 16.50, 16.49, 9.71, 10.18, 8.82),
        },
        "other_funds": {
            "mean": _MEAN["other_funds"],
            "sharpe_only": (16.82, 16.79, 15.94, 13.05, 12.96, 13.34),
            "correlation_only": (19.02, 19.00, 19.23, 13.89, 13.79, 14.87),
            "pm_only": (16.62, 16.57, 15.38, 13.19, 13.09, 13.16),
            "conventional": (17.33, 17.34, 16.47, 13.17, 13.06, 12.85),
            "conventional_pm": (17.10, 17.10, 15.96, 13.02, 12.91, 12.69),
        },
        "held_out": {
            "mean": _MEAN["held_out"],
            "sharpe_only": (17.66, 18.19, 18.06, 10.72, 11.48, 11.36),
            "correlation_only": (18.12, 18.56, 20.34, 10.50, 11.23, 12.52),
            "pm_only": (16.73, 17.29, 16.82, 10.32, 11.10, 10.76),
            "conventional": (17.90, 18.50, 22.64, 10.70, 11.42, 11.53),
            "conventional_pm": (17.25, 17.90, 23.30, 10.28, 10.98, 11.38),
        },
    },
}
CARRY_FORWARD_RMSE = (3.26, 4.34, 3.63, 2.39, 2.80, 2.69)  # s. 5.3 and Appendix E.2


def column(measure: str, quarter: str) -> int:
    """Position of (measure, quarter) in the six-value tuples."""
    return COLUMNS.index((measure, quarter))


def count_verdict(value: int, paper: int) -> str:
    """Sample counts are exact results of the paper."""
    return "reproduced" if value == paper else "not reproduced"


def verdict(value: float, paper: float) -> str:
    """'reproduced' within 10% of the paper's value with the same sign, 'not reproduced'
    beyond 50% or with the opposite sign, otherwise 'partially reproduced'."""
    if paper == 0:
        return "reproduced" if abs(value) < 0.005 else "not reproduced"
    if value * paper < 0 or abs(value - paper) > 0.5 * abs(paper):
        return "not reproduced"
    return "reproduced" if abs(value - paper) <= 0.1 * abs(paper) else "partially reproduced"
