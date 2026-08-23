import pandas as pd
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


def run_pipeline(input_path: str = "2/data pack/case-export-2023-2025.csv", output_path: str = "cleaned_case_data.csv"):
    """
    Executes the full data cleaning and standardization pipeline:
    1. Load raw dataset & report initial count.
    2. Deduplicate by stripped/uppercase case_id, keeping first occurrence.
    3. Parse intake_date & closure_date with mixed format parsing, extract intake_year.
    4. Standardize category variations into 5 clean buckets.
    5. Compute duration_days (closure_date - intake_date).
    6. Isolate negative duration records into an error dataframe.
    7. Export clean valid closed cases (status == 'Closed' and duration_days >= 0).
    8. Print audit totals.
    """
    raw_file = Path(input_path)
    if not raw_file.exists():
        raise FileNotFoundError(f"Input file not found at {input_path}")

    # 1. Load the raw dataset and report the initial record count
    df_raw = pd.read_csv(raw_file)
    initial_count = len(df_raw)

    # 2. Deduplicate records by stripping whitespace and converting case_id to uppercase, keeping first occurrence
    df = df_raw.copy()
    df['case_id'] = df['case_id'].astype(str).str.strip().str.upper()
    df_dedup = df.drop_duplicates(subset=['case_id'], keep='first').copy()
    duplicates_dropped = initial_count - len(df_dedup)

    # 3. Parse intake_date and closure_date using mixed format parsing and extract intake_year
    df_dedup['intake_date'] = pd.to_datetime(df_dedup['intake_date'], format='mixed', errors='coerce')
    df_dedup['closure_date'] = pd.to_datetime(df_dedup['closure_date'], format='mixed', errors='coerce')
    df_dedup['intake_year'] = df_dedup['intake_date'].dt.year

    # 4. Standardize the 40 raw variations in category into 5 clean buckets
    df_dedup['category'] = df_dedup['category'].apply(standardize_category)

    # 5. Compute duration_days as (closure_date - intake_date)
    df_dedup['duration_days'] = (df_dedup['closure_date'] - df_dedup['intake_date']).dt.days

    # 6. Isolate records with negative duration (closure_date < intake_date) into a separate error dataframe
    error_df = df_dedup[df_dedup['duration_days'] < 0].copy()
    corrupted_negative_count = len(error_df)

    # 7. Export the clean, valid closed cases (status == 'Closed' and duration_days >= 0) to cleaned_case_data.csv
    clean_mask = (df_dedup['status'] == 'Closed') & (df_dedup['duration_days'] >= 0)
    df_clean = df_dedup[clean_mask].copy()

    # Format year and duration as integer for export
    df_clean['intake_year'] = df_clean['intake_year'].astype(int)
    df_clean['duration_days'] = df_clean['duration_days'].astype(int)

    df_clean.to_csv(output_path, index=False)
    final_clean_count = len(df_clean)

    # 8. Print audit totals
    print("=== AUDIT TOTALS ===")
    print(f"Initial raw rows:                          {initial_count}")
    print(f"Duplicates dropped:                        {duplicates_dropped}")
    print(f"Corrupted negative duration records:       {corrupted_negative_count}")
    print(f"Final clean rows saved:                    {final_clean_count}")

    return {
        "initial_count": initial_count,
        "duplicates_dropped": duplicates_dropped,
        "corrupted_negative_count": corrupted_negative_count,
        "final_clean_count": final_clean_count,
        "df_clean": df_clean,
        "error_df": error_df
    }


if __name__ == "__main__":
    run_pipeline()
