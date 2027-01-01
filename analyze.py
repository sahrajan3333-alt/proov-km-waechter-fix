# SUMMARY: Breakdowns are driven by km since last service (strongest), then daily driving and load.
# Total mileage and age do NOT matter here: broken-down and healthy cars have the same averages.
#
# analyze.py
# Make KM-Waechter smarter. The 80% rule only warns you once a car is nearly worn. Here we find
# which cars are most likely to break down SOON, from their history, and rank them by risk, so the
# fleet team fixes the risky ones first.
#
# fleet_history.csv has one row per car (120 of them) and a "broke_down" column (1 = it later
# broke down).

import pandas as pd

ID_COLUMN = "car_id"
TARGET = "broke_down"
MIN_SEPARATION = 0.10       # a column must beat a coin flip (AUC 0.5) by at least this much


def separation(df: pd.DataFrame, column: str) -> float:
    """Return the AUC: chance that a random broken-down car has a higher value than a healthy one.

    0.5 means the column tells the groups apart no better than a coin flip; 1.0 or 0.0 is perfect.
    """
    ranks = df[column].rank()
    broke = df[TARGET] == 1
    n_broke, n_ok = broke.sum(), (~broke).sum()
    return (ranks[broke].sum() - n_broke * (n_broke + 1) / 2) / (n_broke * n_ok)


def compare_groups(df: pd.DataFrame) -> pd.DataFrame:
    """Compare broken-down and healthy cars column by column."""
    features = [c for c in df.columns if c not in (ID_COLUMN, TARGET)]
    table = df.groupby(TARGET)[features].mean().T
    table.columns = ["mean_ok", "mean_broke"]
    table["separation"] = [separation(df, c) for c in features]
    table["matters"] = (table["separation"] - 0.5).abs() >= MIN_SEPARATION
    return table


def risk_scores(df: pd.DataFrame, table: pd.DataFrame) -> pd.Series:
    """Score each car 0-100 from the columns that separate the groups.

    Each useful column becomes a 0-1 "how high is this car compared with the fleet" rank.
    Columns where LOW values mean risk are flipped. Columns that separate better weigh more.
    """
    useful = table[table["matters"]]
    weights = (useful["separation"] - 0.5).abs()
    total = 0
    for column, strength in weights.items():
        rank = df[column].rank(pct=True)
        if useful.loc[column, "separation"] < 0.5:
            rank = 1 - rank
        total = total + rank * strength
    score = total / weights.sum() * 100
    return (score - score.min()) / (score.max() - score.min()) * 100


def main() -> None:
    """Run the analysis and print the comparison and the top 10 risky cars."""
    df = pd.read_csv("fleet_history.csv")
    print(f"{len(df)} cars, {int(df[TARGET].sum())} broke down\n")

    table = compare_groups(df)
    print("Broken-down vs healthy cars (separation 0.5 = no signal):")
    print(table.round(2).to_string(), "\n")

    df["risk"] = risk_scores(df, table).round(1)
    useful = list(table.index[table["matters"]])
    print(f"Columns used for the score: {', '.join(useful)}\n")

    ranked = df.sort_values("risk", ascending=False)
    print("Top 10 cars by risk (0-100):")
    print(ranked[[ID_COLUMN, "risk", TARGET] + useful].head(10).to_string(index=False))

    check = separation(df.assign(score=df["risk"]), "score")
    print(f"\nSanity check: the score separates broken-down cars with AUC {check:.2f}")


if __name__ == "__main__":
    main()
