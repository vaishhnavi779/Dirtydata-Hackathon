import pandas as pd
import numpy as np
from pathlib import Path


def standardize_category(val) -> str:
    """
    Standardize raw category strings into 5 clean buckets:
    - Standard
    - Complex
    - Expedited
    - Review
    - Appeal
    """
    if pd.isna(val):
        return 'Other'
    val_str = str(val).strip().lower()
    if any(k in val_str for k in ['std', 'standard', 'routine', 'normal']):
        return 'Standard'
    elif any(k in val_str for k in ['cmplx', 'complex', 'multi-agency', 'multi agency', 'complicated']):
        return 'Complex'
    elif any(k in val_str for k in ['exp', 'rush', 'fast track', 'urgent']):
        return 'Expedited'
    elif any(k in val_str for k in ['rev', 'review', 'annual']):
        return 'Review'
    elif any(k in val_str for k in ['app', 'appeal', 'panel']):
        return 'Appeal'
    return 'Other'


def find_file(filename: str, search_locations: list) -> Path:
    """Helper to locate input CSV files across potential search directories."""
    for loc in search_locations:
        p = Path(loc) / filename if not str(loc).endswith(filename) else Path(loc)
        if p.exists():
            return p
    raise FileNotFoundError(f"Could not locate '{filename}'. Checked: {search_locations}")


def run_pipeline(
    primary_path: str = "2/data pack/case-export-2023-2025.csv",
    supplementary_path: str = "case-export-supplementary.csv",
    output_path: str = "cleaned_case_data.csv"
):
    """
    Executes the data reconciliation & cleaning pipeline:
    1. Ingests primary & supplementary exports.
    2. Standardizes supplementary schema.
    3. Normalizes case_id (stripped & uppercase).
    4. Reconciles datasets (supplementary values authoritative for overlapping records).
    5. Normalizes category values into 5 operational buckets.
    6. Parses dates with mixed format parsing & calculates duration_days.
    7. Filters out negative duration cases and unclosed open cases.
    8. Exports updated cleaned_case_data.csv and reports audit totals.
    """
    # 1. Ingest datasets
    prim_file = find_file(
        "case-export-2023-2025.csv",
        [primary_path, "2/data pack/case-export-2023-2025.csv", "case-export-2023-2025.csv"]
    )
    supp_file = find_file(
        "case-export-supplementary.csv",
        [supplementary_path, "case-export-supplementary.csv", "2/case-export-supplementary.csv", "2/data pack/case-export-supplementary.csv"]
    )

    df_prim_raw = pd.read_csv(prim_file)
    df_supp_raw = pd.read_csv(supp_file)

    initial_prim_rows = len(df_prim_raw)
    initial_supp_rows = len(df_supp_raw)

    # 2. Standardize supplementary schema
    supp_rename = {
        'reference': 'case_id',
        'office': 'district',
        'opened': 'intake_date',
        'closed': 'closure_date',
        'case_type': 'category',
        'band': 'priority',
        'worker': 'caseworker_id'
    }
    df_supp_std = df_supp_raw.rename(columns=supp_rename).copy()

    # 3. Normalize case_id casing to uppercase & strip whitespace
    df_prim_raw['case_id'] = df_prim_raw['case_id'].astype(str).str.strip().str.upper()
    df_supp_std['case_id'] = df_supp_std['case_id'].astype(str).str.strip().str.upper()

    # Deduplicate primary dataset keeping first occurrence
    df_prim_dedup = df_prim_raw.drop_duplicates(subset=['case_id'], keep='first').copy()
    df_supp_dedup = df_supp_std.drop_duplicates(subset=['case_id'], keep='first').copy()

    # 4. Merge / Reconcile records
    prim_indexed = df_prim_dedup.set_index('case_id')
    supp_indexed = df_supp_dedup.set_index('case_id')

    overlapping_ids = prim_indexed.index.intersection(supp_indexed.index)
    overlapping_count = len(overlapping_ids)

    # Start reconciliation with primary records
    reconciled = prim_indexed.copy()

    # Update overlapping records with supplementary values as authoritative
    for col in supp_indexed.columns:
        if col not in reconciled.columns:
            reconciled[col] = np.nan
        reconciled.loc[overlapping_ids, col] = supp_indexed.loc[overlapping_ids, col]

    # Include supplementary-only records
    supp_only_ids = supp_indexed.index.difference(prim_indexed.index)
    supp_only_records = supp_indexed.loc[supp_only_ids]

    df_combined = pd.concat([reconciled, supp_only_records], axis=0).reset_index()

    # 5. Apply standard category normalization across all records
    df_combined['category'] = df_combined['category'].apply(standardize_category)

    # 6. Parse dates with mixed format support & compute duration_days
    df_combined['intake_date'] = pd.to_datetime(df_combined['intake_date'], format='mixed', errors='coerce')
    df_combined['closure_date'] = pd.to_datetime(df_combined['closure_date'], format='mixed', errors='coerce')
    df_combined['intake_year'] = df_combined['intake_date'].dt.year
    df_combined['duration_days'] = (df_combined['closure_date'] - df_combined['intake_date']).dt.days

    # Infer status: Closed if closure_date is present, else Open
    df_combined['status'] = df_combined['closure_date'].apply(
        lambda val: 'Closed' if pd.notna(val) else 'Open'
    )

    # 7. Isolate corrupt negative duration records and filter valid closed cases
    corrupt_negative_mask = df_combined['duration_days'] < 0
    corrupt_negative_count = corrupt_negative_mask.sum()
    error_df = df_combined[corrupt_negative_mask].copy()

    clean_closed_mask = (df_combined['status'] == 'Closed') & (df_combined['duration_days'] >= 0)
    df_clean = df_combined[clean_closed_mask].copy()

    # Format numeric integer columns cleanly for CSV export
    df_clean['intake_year'] = df_clean['intake_year'].astype(int)
    df_clean['duration_days'] = df_clean['duration_days'].astype(int)

    # Standardize column order for exported CSV
    output_columns = [
        'case_id', 'client_ref', 'district', 'intake_date', 'closure_date',
        'status', 'category', 'priority', 'caseworker_id', 'contact_count',
        'intake_year', 'duration_days'
    ]
    # Ensure all output columns exist
    for col in output_columns:
        if col not in df_clean.columns:
            df_clean[col] = np.nan

    df_clean = df_clean[output_columns]
    df_clean.to_csv(output_path, index=False)
    final_clean_count = len(df_clean)

    # 8. Print audit totals
    print("=== PIPELINE RECONCILIATION AUDIT TOTALS ===")
    print(f"Initial Primary Rows:                      {initial_prim_rows:,}")
    print(f"Initial Supplementary Rows:                {initial_supp_rows:,}")
    print(f"Overlapping IDs Updated (Supp Authoritative): {overlapping_count:,}")
    print(f"Corrupt Negative Duration Records Dropped: {corrupt_negative_count:,}")
    print(f"Final Clean Rows Saved to '{output_path}':   {final_clean_count:,}")

    return {
        "initial_prim_rows": initial_prim_rows,
        "initial_supp_rows": initial_supp_rows,
        "overlapping_count": overlapping_count,
        "corrupt_negative_count": corrupt_negative_count,
        "final_clean_count": final_clean_count,
        "df_clean": df_clean,
        "error_df": error_df
    }


if __name__ == "__main__":
    run_pipeline()
