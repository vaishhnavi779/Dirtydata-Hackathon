import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def run_analysis(
    clean_csv_path: str = "cleaned_case_data.csv",
    raw_csv_path: str = "2/data pack/case-export-2023-2025.csv"
):
    """
    Computes updated aggregate metrics on the reconciled dataset (cleaned_case_data.csv)
    and prints key statistical summaries across intake years, districts, and categories.
    """
    clean_file = Path(clean_csv_path)
    raw_file = Path(raw_csv_path)

    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at '{clean_csv_path}'. Please run pipeline.py first.")

    df_clean = pd.read_csv(clean_file)
    df_raw = pd.read_csv(raw_file) if raw_file.exists() else None

    print("=" * 80)
    print("      RECONCILED DATASET AGGREGATE STATISTICAL ANALYSIS REPORT      ")
    print("=" * 80)

    # 1. Annual Mean and Median Closure Days
    print("\n[1] ANNUAL CLOSURE DURATION TRENDS (MEAN & MEDIAN)")
    annual_stats = df_clean.groupby("intake_year")["duration_days"].agg(["mean", "median", "std", "count"]).reset_index()
    print(annual_stats.to_string(index=False))

    mean_2023 = annual_stats.loc[annual_stats["intake_year"] == 2023, "mean"].values[0]
    mean_2025 = annual_stats.loc[annual_stats["intake_year"] == 2025, "mean"].values[0]
    median_2023 = annual_stats.loc[annual_stats["intake_year"] == 2023, "median"].values[0]
    median_2025 = annual_stats.loc[annual_stats["intake_year"] == 2025, "median"].values[0]

    print(f"\n- Overall Mean Change (2023 -> 2025):   {mean_2025 - mean_2023:+.2f} days ({mean_2023:.2f}d -> {mean_2025:.2f}d)")
    print(f"- Overall Median Change (2023 -> 2025): {median_2025 - median_2023:+.2f} days ({median_2023:.1f}d -> {median_2025:.1f}d)")

    # 2. District-Level Mean Turnaround Changes
    print("\n[2] DISTRICT-LEVEL MEAN TURNAROUND TRENDS")
    district_pivot = df_clean.pivot_table(index="intake_year", columns="district", values="duration_days", aggfunc="mean")
    print(district_pivot.to_string())

    print("\n- District Net Changes (2023 vs 2025):")
    if 2023 in district_pivot.index and 2025 in district_pivot.index:
        d_diff = district_pivot.loc[2025] - district_pivot.loc[2023]
        for dist, diff in d_diff.items():
            val_2023 = district_pivot.loc[2023, dist]
            val_2025 = district_pivot.loc[2025, dist]
            pct_change = (diff / val_2023) * 100
            print(f"  * {dist:15s}: {diff:+.2f} days ({pct_change:+.1f}%) | 2023: {val_2023:.2f}d -> 2025: {val_2025:.2f}d")

    # 3. Category-Level Turnaround Breakdowns
    print("\n[3] CATEGORY-LEVEL MEAN TURNAROUND BREAKDOWNS")
    categories_order = ["Standard", "Complex", "Expedited", "Review", "Appeal"]
    category_pivot = df_clean.pivot_table(index="category", columns="intake_year", values="duration_days", aggfunc="mean")
    category_pivot = category_pivot.reindex(categories_order)
    print(category_pivot.to_string())

    print("\n- Category Net Changes Across Agency (2023 vs 2025):")
    if 2023 in category_pivot.columns and 2025 in category_pivot.columns:
        c_diff = category_pivot[2025] - category_pivot[2023]
        for cat, diff in c_diff.items():
            v23 = category_pivot.loc[cat, 2023]
            v25 = category_pivot.loc[cat, 2025]
            print(f"  * {cat:12s}: {diff:+.2f} days | 2023: {v23:.2f}d -> 2025: {v25:.2f}d")

    # 4. Weybridge Deep Dive Category Breakdown
    print("\n[4] WEYBRIDGE DISTRICT CATEGORY DEEP DIVE")
    weybridge_df = df_clean[df_clean["district"] == "Weybridge"]
    weybridge_cat = weybridge_df.pivot_table(index="category", columns="intake_year", values="duration_days", aggfunc="mean")
    weybridge_cat = weybridge_cat.reindex(categories_order)
    print(weybridge_cat.to_string())

    print("\n- Weybridge Category Surge (2023 vs 2025):")
    if 2023 in weybridge_cat.columns and 2025 in weybridge_cat.columns:
        w_diff = weybridge_cat[2025] - weybridge_cat[2023]
        for cat, diff in w_diff.items():
            wv23 = weybridge_cat.loc[cat, 2023]
            wv25 = weybridge_cat.loc[cat, 2025]
            print(f"  * {cat:12s}: {diff:+.2f} days | 2023: {wv23:.2f}d -> 2025: {wv25:.2f}d")

    # 5. Generate and Save 2x2 Visual Dashboard
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    fig.suptitle("Case Processing Performance & Bottleneck Analysis (Reconciled Dataset)", fontsize=16, fontweight="bold", y=0.98)

    # Panel 1: Mean vs Median
    axes[0, 0].plot(annual_stats["intake_year"], annual_stats["mean"], marker="o", color="#1f77b4", linewidth=2.5, label="Mean Duration")
    axes[0, 0].plot(annual_stats["intake_year"], annual_stats["median"], marker="s", color="#ff7f0e", linewidth=2.5, linestyle="--", label="Median Duration")
    axes[0, 0].set_title("Q1: Macro Closure Duration Trend (2023–2025)", fontweight="bold")
    axes[0, 0].set_xlabel("Intake Year", fontweight="bold")
    axes[0, 0].set_ylabel("Duration (Days)", fontweight="bold")
    axes[0, 0].set_xticks([2023, 2024, 2025])
    axes[0, 0].legend()

    # Panel 2: District Trends
    district_colors = {"Ash Hill": "#2b5c8f", "Calder Central": "#1b9e77", "Northgate": "#7570b3", "Weybridge": "#d62728"}
    for dist in district_pivot.columns:
        is_w = (dist == "Weybridge")
        axes[0, 1].plot(
            district_pivot.index, district_pivot[dist],
            marker="o" if is_w else "s", label=dist, color=district_colors.get(dist, "#333"),
            linewidth=3.0 if is_w else 1.8, linestyle="-" if is_w else "--"
        )
    axes[0, 1].set_title("Q2: Mean Duration by District (Weybridge Bottleneck)", fontweight="bold")
    axes[0, 1].set_xlabel("Intake Year", fontweight="bold")
    axes[0, 1].set_ylabel("Mean Duration (Days)", fontweight="bold")
    axes[0, 1].set_xticks([2023, 2024, 2025])
    axes[0, 1].legend()

    # Panel 3: Weybridge Category Surge
    weybridge_cat[[2023, 2025]].plot(kind="bar", ax=axes[1, 0], color=["#4c72b0", "#d62728"], width=0.7, edgecolor="black")
    axes[1, 0].set_title("Q2 Deep Dive: Weybridge Surge by Category (2023 vs 2025)", fontweight="bold")
    axes[1, 0].set_xlabel("Category", fontweight="bold")
    axes[1, 0].set_ylabel("Mean Duration (Days)", fontweight="bold")
    axes[1, 0].tick_params(axis="x", rotation=0)
    axes[1, 0].legend(["2023", "2025"])

    # Panel 4: Priority Availability
    if df_raw is not None:
        df_raw_dates = df_raw.copy()
        df_raw_dates["intake_year"] = pd.to_datetime(df_raw_dates["intake_date"], format="mixed", errors="coerce").dt.year
        df_raw_dates["priority_clean"] = df_raw_dates["priority"].fillna("Missing")
        prio_pct = pd.crosstab(df_raw_dates["intake_year"], df_raw_dates["priority_clean"], normalize="index") * 100
        prio_pct = prio_pct.reindex(columns=["Missing", "Low", "Medium", "High"])
        prio_pct.plot(kind="bar", stacked=True, ax=axes[1, 1], color=["#9e9e9e", "#9ecae1", "#3182bd", "#08519c"], width=0.55, edgecolor="black")
    axes[1, 1].set_title("Q3: Priority Availability (100% Missing in 2023)", fontweight="bold")
    axes[1, 1].set_xlabel("Intake Year", fontweight="bold")
    axes[1, 1].set_ylabel("Percentage (%)", fontweight="bold")
    axes[1, 1].tick_params(axis="x", rotation=0)
    axes[1, 1].legend(title="Priority Tier", bbox_to_anchor=(1.02, 1), loc="upper left")

    plt.tight_layout()
    plt.savefig("analysis_visualizations.png", dpi=300)
    plt.close()

    print("\nVisualization saved to 'analysis_visualizations.png'.")
    print("=" * 80)


if __name__ == "__main__":
    run_analysis()