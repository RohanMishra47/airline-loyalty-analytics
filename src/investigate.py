"""Statistical tests supporting the loyalty-tier findings."""

import sqlite3

import pandas as pd
from scipy.stats import kruskal, mannwhitneyu

from src.db import DB_PATH


def test_clv_by_loyalty_card():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql('SELECT "Loyalty Card", CLV FROM clean_loyalty_history', conn)

    print(df.groupby("Loyalty Card")["CLV"].agg(["count", "mean", "median"]))

    groups = {k: v["CLV"] for k, v in df.groupby("Loyalty Card")}
    print("Kruskal-Wallis (all tiers):", kruskal(*groups.values()))

    u = mannwhitneyu(groups["Star"], groups["Nova"])
    prob = u.statistic / (len(groups["Star"]) * len(groups["Nova"]))
    print("Mann-Whitney U (Star vs Nova):", u)
    print(f"P(random Star CLV > random Nova CLV): {prob:.3f}")


if __name__ == "__main__":
    test_clv_by_loyalty_card()
