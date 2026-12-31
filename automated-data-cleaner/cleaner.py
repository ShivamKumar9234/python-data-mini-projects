import os
import re
import json
from typing import Dict, Tuple, Any

import pandas as pd

INPUT_PATH = os.path.join("data", "sample_messy.csv")


def load_dataset(path: str) -> pd.DataFrame:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")

    return pd.read_csv(path, dtype=str)


def inspect_raw_data(df: pd.DataFrame) -> Dict[str, Any]:
    print("=" * 60)
    print("RAW DATA AUDIT")
    print("=" * 60)
    print(f"Rows: {df.shape[0]} | Columns: {df.shape[1]}")
    print("Columns:", list(df.columns))
    print("\nMissing / Null counts (raw):")
    print(df.isna().sum())
    print("\nExact duplicate rows (raw):", df.duplicated().sum())
    print(df.head(3).to_string(index=False))
    
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": list(df.columns),
        "missing_counts": df.isna().sum().to_dict(),
        "exact_duplicates": int(df.duplicated().sum()),
    }


def normalize_columns_and_strings(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    cleaned = df.copy()
    cleaned.columns = [
        re.sub(r"[^a-z0-9]+", "_", col.strip().lower()).strip("_")
        for col in cleaned.columns
    ]

    text_cols = ["order_id", "city", "category", "payment_status", "order_date"]
    empty_to_na = 0

    for col in text_cols:
        if col not in cleaned.columns:
            continue
        series = cleaned[col].astype(str).str.strip()
        blank_mask = series.isin(["", "nan", "none", "null", "n/a", "na"])
        empty_to_na += int(blank_mask.sum())
        cleaned[col] = series.where(~blank_mask, pd.NA)

    if "order_id" in cleaned.columns:
        cleaned["order_id"] = cleaned["order_id"].str.upper()
    if "city" in cleaned.columns:
        cleaned["city"] = cleaned["city"].str.title()
    if "category" in cleaned.columns:
        cleaned["category"] = cleaned["category"].str.title()
    if "payment_status" in cleaned.columns:
        cleaned["payment_status"] = cleaned["payment_status"].str.title()

    return cleaned, {"empty_strings_converted_to_na": empty_to_na}


def parse_numeric_and_dates(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    cleaned = df.copy()

    stats = {
        "invalid_amount_coerced": 0,
        "non_positive_amounts_flagged": 0,
        "invalid_delivery_mins_coerced": 0,
        "delivery_outliers_flagged": 0,
        "invalid_dates_coerced": 0,
    }

    if "order_amount" in cleaned.columns:
        raw_amt = cleaned["order_amount"]
        stripped_amt = raw_amt.astype(str).str.replace(r"[₹,\s]", "", regex=True)

        amt_num = pd.to_numeric(stripped_amt, errors="coerce")
        stats["invalid_amount_coerced"] = int((raw_amt.notna() & amt_num.isna()).sum())
        cleaned["order_amount"] = amt_num

        non_pos_mask = amt_num.notna() & (amt_num <= 0)
        stats["non_positive_amounts_flagged"] = int(non_pos_mask.sum())
        cleaned["amount_issue_flag"] = non_pos_mask

    if "delivery_mins" in cleaned.columns:
        raw_mins = cleaned["delivery_mins"]
        mins_num = pd.to_numeric(raw_mins, errors="coerce")
        stats["invalid_delivery_mins_coerced"] = int((raw_mins.notna() & mins_num.isna()).sum())
        cleaned["delivery_mins"] = mins_num

        outlier_mask = mins_num.notna() & ((mins_num <= 0) | (mins_num > 180))
        stats["delivery_outliers_flagged"] = int(outlier_mask.sum())
        cleaned["delivery_outlier_flag"] = outlier_mask

    if "order_date" in cleaned.columns:
        raw_dates = cleaned["order_date"]
        parsed_dates = pd.to_datetime(raw_dates, format="mixed", dayfirst=True, errors="coerce")
        stats["invalid_dates_coerced"] = int((raw_dates.notna() & parsed_dates.isna()).sum())
        cleaned["order_date"] = parsed_dates.dt.strftime("%Y-%m-%d")

    return cleaned, stats


def deduplicate_records(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    before_rows = len(df)
    exact_dups = int(df.duplicated().sum())
    deduped = df.drop_duplicates().copy()

    dup_order_ids = 0
    if "order_id" in deduped.columns:
        dup_order_ids = int(deduped["order_id"].dropna().duplicated().sum())

    return deduped, {
        "rows_before_dedup": before_rows,
        "exact_duplicates_removed": exact_dups,
        "remaining_duplicate_order_ids": dup_order_ids,
        "rows_after_dedup": len(deduped),
    }


def impute_missing_values(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    imputed = df.copy()
    stats: Dict[str, Any] = {}

    # Fill missing city with "Unknown"
    if "city" in imputed.columns:
        city_missing = int(imputed["city"].isna().sum())
        imputed["city"] = imputed["city"].fillna("Unknown")
        stats["city_missing_filled"] = city_missing

    # Fill missing order_amount with median (excluding <= 0 or NaN)
    if "order_amount" in imputed.columns:
        valid_amounts = imputed["order_amount"][
            (imputed["order_amount"].notna()) & (imputed["order_amount"] > 0)
        ]
        amount_median = float(valid_amounts.median()) if len(valid_amounts) > 0 else 0.0
        amount_missing = int(imputed["order_amount"].isna().sum())
        imputed["order_amount"] = imputed["order_amount"].fillna(amount_median)
        stats["order_amount_median"] = amount_median
        stats["order_amount_missing_filled"] = amount_missing

    # Fill missing delivery_mins with median (excluding outliers/NaN)
    if "delivery_mins" in imputed.columns:
        outlier_col = "delivery_outlier_flag" if "delivery_outlier_flag" in imputed.columns else None
        if outlier_col:
            valid_delivery = imputed["delivery_mins"][
                (imputed["delivery_mins"].notna()) & (~imputed[outlier_col])
            ]
        else:
            valid_delivery = imputed["delivery_mins"][imputed["delivery_mins"].notna()]
        
        delivery_median = float(valid_delivery.median()) if len(valid_delivery) > 0 else 0.0
        delivery_missing = int(imputed["delivery_mins"].isna().sum())
        imputed["delivery_mins"] = imputed["delivery_mins"].fillna(delivery_median)
        stats["delivery_mins_median"] = delivery_median
        stats["delivery_mins_missing_filled"] = delivery_missing

    return imputed, stats


def export_outputs(df_clean: pd.DataFrame, audit_report: Dict[str, Any], output_dir: str = "output") -> Dict[str, str]:
    os.makedirs(output_dir, exist_ok=True)
    
    csv_path = os.path.join(output_dir, "cleaned_orders.csv")
    json_path = os.path.join(output_dir, "audit_report.json")
    
    df_clean.to_csv(csv_path, index=False)
    
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)
    
    return {
        "csv": csv_path,
        "json": json_path,
    }


def main() -> None:
    df_raw = load_dataset(INPUT_PATH)
    raw_audit = inspect_raw_data(df_raw)

    df_norm, norm_stats = normalize_columns_and_strings(df_raw)
    df_typed, type_stats = parse_numeric_and_dates(df_norm)
    df_deduped, dup_stats = deduplicate_records(df_typed)
    df_clean, impute_stats = impute_missing_values(df_deduped)

    print("\n" + "=" * 60)
    print("PHASE 2 CLEANING AUDIT")
    print("=" * 60)
    print("Normalization:", norm_stats)
    print("Type & Range Checks:", type_stats)
    print("Deduplication:", dup_stats)
    
    print("\n" + "=" * 60)
    print("PHASE 3 IMPUTATION & EXPORT")
    print("=" * 60)
    print("Imputation:", impute_stats)
    print("\nCleaned preview:")
    print(df_clean.to_string(index=False))

    audit_report = {
        "raw_audit": raw_audit,
        "normalization": norm_stats,
        "type_and_range_checks": type_stats,
        "deduplication": dup_stats,
        "imputation": impute_stats,
    }

    output_paths = export_outputs(df_clean, audit_report)
    print("\n" + "=" * 60)
    print("FILES SAVED")
    print("=" * 60)
    print(f"Cleaned CSV: {output_paths['csv']}")
    print(f"Audit JSON:  {output_paths['json']}")


if __name__ == "__main__":
    main()
