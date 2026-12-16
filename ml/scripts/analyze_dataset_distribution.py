import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)


def main():
    df = pd.read_csv(DATA_FILE)

    print("\nPRICEWISE AI - DATASET DISTRIBUTION")
    print("=" * 65)

    # Source distribution
    print("\n1. SOURCE DISTRIBUTION")
    print(df["source_name"].value_counts().to_string())

    # Price distribution
    bins = [0, 30000, 40000, 50000, 60000, float("inf")]
    labels = [
        "Below 30K",
        "30K-40K",
        "40K-50K",
        "50K-60K",
        "60K+",
    ]

    df["price_range"] = pd.cut(
        df["asking_price_bdt"],
        bins=bins,
        labels=labels,
        right=False,
    )

    print("\n2. PRICE DISTRIBUTION")
    print(df["price_range"].value_counts(sort=False).to_string())

    # Cross-tabulation
    print("\n3. SOURCE VS PRICE RANGE")
    print(
        pd.crosstab(
            df["source_name"],
            df["price_range"]
        ).to_string()
    )

    # Brand vs price
    print("\n4. BRAND VS PRICE RANGE")
    print(
        pd.crosstab(
            df["brand"],
            df["price_range"]
        ).to_string()
    )

    # Condition vs price
    print("\n5. CONDITION VS PRICE RANGE")
    print(
        pd.crosstab(
            df["condition"],
            df["price_range"]
        ).to_string()
    )


if __name__ == "__main__":
    main()