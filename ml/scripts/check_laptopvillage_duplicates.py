
import re
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

EXISTING_FILE = (
    BASE_DIR / "data" / "processed"
    / "bangladesh_used_laptops_combined.csv"
)

NEW_FILE = (
    BASE_DIR / "data" / "raw"
    / "pricewise_laptopvillage_used_laptops.csv"
)


def normalize(value):
    if pd.isna(value):
        return ""

    value = str(value).lower().strip()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def normalize_url(value):
    if pd.isna(value):
        return ""

    return str(value).strip().rstrip("/").lower()


def prepare(df):
    df = df.copy()

    for col in [
        "brand",
        "model_name",
        "processor",
    ]:
        df[f"{col}_normalized"] = df[col].apply(normalize)

    for col in ["ram_gb", "storage_gb"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["source_url_normalized"] = (
        df["source_url"].apply(normalize_url)
    )

    return df


def main():
    print("\nPRICEWISE AI - DUPLICATE CHECK")
    print("=" * 60)

    existing = pd.read_csv(EXISTING_FILE)
    new = pd.read_csv(NEW_FILE)

    existing = prepare(existing)
    new = prepare(new)

    print(f"Existing records: {len(existing)}")
    print(f"New Laptop Village records: {len(new)}")

    # 1. Exact URL matches
    existing_urls = set(
        existing["source_url_normalized"]
    )

    new["exact_url_duplicate"] = (
        new["source_url_normalized"].isin(existing_urls)
    )

    exact_url_matches = new[
        new["exact_url_duplicate"]
    ]

    print("\n1. EXACT URL DUPLICATES")
    print("-" * 60)

    if exact_url_matches.empty:
        print("No exact URL duplicates found.")
    else:
        print(
            exact_url_matches[
                ["brand", "model_name", "source_url"]
            ].to_string(index=False)
        )

    # 2. Same brand, model, processor, RAM and storage
    comparison_columns = [
        "brand_normalized",
        "model_name_normalized",
        "processor_normalized",
        "ram_gb",
        "storage_gb",
    ]

    existing_signatures = set(
        map(
            tuple,
            existing[comparison_columns].itertuples(
                index=False,
                name=None,
            ),
        )
    )

    new["same_configuration"] = [
        tuple(row) in existing_signatures
        for row in new[comparison_columns].itertuples(
            index=False,
            name=None,
        )
    ]

    config_matches = new[new["same_configuration"]]

    print("\n2. SAME CONFIGURATION MATCHES")
    print("-" * 60)

    if config_matches.empty:
        print("No same-configuration matches found.")
    else:
        print(
            config_matches[
                [
                    "brand",
                    "model_name",
                    "processor",
                    "ram_gb",
                    "storage_gb",
                    "asking_price_bdt",
                ]
            ].to_string(index=False)
        )

    # 3. Same brand and model candidates
    model_columns = [
        "brand_normalized",
        "model_name_normalized",
    ]

    existing_models = set(
        map(
            tuple,
            existing[model_columns].itertuples(
                index=False,
                name=None,
            ),
        )
    )

    new["same_model_candidate"] = [
        tuple(row) in existing_models
        for row in new[model_columns].itertuples(
            index=False,
            name=None,
        )
    ]

    model_matches = new[new["same_model_candidate"]]

    print("\n3. SAME BRAND + MODEL CANDIDATES")
    print("-" * 60)

    if model_matches.empty:
        print("No same-model candidates found.")
    else:
        print(
            model_matches[
                [
                    "brand",
                    "model_name",
                    "processor",
                    "ram_gb",
                    "storage_gb",
                    "asking_price_bdt",
                    "same_configuration",
                ]
            ].to_string(index=False)
        )

    print("\n" + "=" * 60)
    print("DUPLICATE CHECK SUMMARY")
    print("=" * 60)

    print(f"Exact URL duplicates: {len(exact_url_matches)}")
    print(f"Same configuration: {len(config_matches)}")
    print(f"Same model candidates: {len(model_matches)}")

    print(
        "\nPotential unique records:",
        len(new) - len(exact_url_matches),
    )

    print("\nNo records have been deleted or merged.")


if __name__ == "__main__":
    main()
