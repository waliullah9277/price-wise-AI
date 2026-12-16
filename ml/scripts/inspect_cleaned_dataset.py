
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_cleaned.csv"
)


def main():
    df = pd.read_csv(FILE)

    print("\n========== MISSING GENERATION ==========")

    missing = df[
        df["processor_generation"].isna()
    ]

    print(
        missing[
            ["brand", "model_name", "processor", "asking_price_bdt"]
        ].to_string(index=False)
    )

    print("\n========== 13TH GENERATION RECORDS ==========")

    gen_13 = df[
        df["processor_generation"] == 13
    ]

    if gen_13.empty:
        print("No 13th Gen records found.")
    else:
        print(
            gen_13[
                ["brand", "model_name", "processor", "asking_price_bdt"]
            ].to_string(index=False)
        )

    print("\n========== PRICE BY SOURCE ==========")

    print(
        df.groupby("source_name")["asking_price_bdt"]
        .agg(["count", "min", "median", "max"])
        .to_string()
    )

    print("\n========== PRICE BY CONDITION ==========")

    print(
        df.groupby("condition")["asking_price_bdt"]
        .agg(["count", "min", "median", "max"])
        .to_string()
    )

    print("\n========== RAM DISTRIBUTION ==========")
    print(df["ram_gb"].value_counts(dropna=False).sort_index())

    print("\n========== STORAGE DISTRIBUTION ==========")
    print(df["storage_gb"].value_counts(dropna=False).sort_index())

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    main()
