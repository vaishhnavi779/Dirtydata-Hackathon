import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path


def create_visualizations(
    clean_csv_path: str = "cleaned_case_data.csv",
    raw_csv_path: str = "2/data pack/case-export-2023-2025.csv",
    output_image_path: str = "analysis_visualizations.png"
):
    """
    Generates a publication-quality 2x2 multi-panel figure analyzing case closure trends:
    - Panel 1: Mean vs. Median closure duration across intake years (2023–2025).
    - Panel 2: Annual Mean duration trends by district (highlighting Weybridge).
    - Panel 3: 2023 vs 2025 Mean duration by category for Weybridge district.
    - Panel 4: Priority distribution (Missing, Low, Medium, High) across intake years (raw data).
    """
    clean_file = Path(clean_csv_path)
    raw_file = Path(raw_csv_path)

    if not clean_file.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at '{clean_csv_path}'. Please run pipeline.py first.")
    if not raw_file.exists():
        raise FileNotFoundError(f"Raw dataset not found at '{raw_csv_path}'.")

    # Load datasets
    df_clean = pd.read_csv(clean_file)
    df_raw = pd.read_csv(raw_file)

    # Set seaborn theme and font styling for publication quality
    sns.set_theme(style="whitegrid", font="sans-serif")
    plt.rcParams.update({
        "font.size": 11,
        "axes.labelsize": 12,
        "axes.titlesize": 13,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "legend.fontsize": 10,
        "figure.titlesize": 16,
        "figure.autolayout": False
    })

    # Create 2x2 grid figure
    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    fig.suptitle("Case Processing Performance & Bottleneck Analysis (2023–2025)", fontsize=17, fontweight="bold", y=0.98)

    # ----------------------------------------------------
    # Panel 1 (Top-Left): Mean vs. Median Closure Duration
    # ----------------------------------------------------
    ax1 = axes[0, 0]
    p1_data = df_clean.groupby("intake_year")["duration_days"].agg(["mean", "median"]).reset_index()

    ax1.plot(
        p1_data["intake_year"], p1_data["mean"],
        marker="o", markersize=8, color="#1f77b4", linewidth=2.5, label="Mean Duration"
    )
    ax1.plot(
        p1_data["intake_year"], p1_data["median"],
        marker="s", markersize=8, color="#ff7f0e", linewidth=2.5, linestyle="--", label="Median Duration"
    )

    # Value annotations on data points
    for _, row in p1_data.iterrows():
        year = int(row["intake_year"])
        ax1.annotate(f"{row['mean']:.1f}d", (year, row["mean"]), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=9.5, fontweight="bold", color="#1f77b4")
        ax1.annotate(f"{row['median']:.1f}d", (year, row["median"]), textcoords="offset points", xytext=(0, -15), ha="center", fontsize=9.5, fontweight="bold", color="#ff7f0e")

    ax1.set_title("Panel 1: Overall Closure Duration Drift (Mean vs. Median)", fontweight="bold", pad=12)
    ax1.set_xlabel("Intake Year", fontweight="bold")
    ax1.set_ylabel("Duration (Days)", fontweight="bold")
    ax1.set_xticks([2023, 2024, 2025])
    ax1.set_ylim(25, 65)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.9)
    ax1.grid(True, linestyle="--", alpha=0.5)

    # ----------------------------------------------------
    # Panel 2 (Top-Right): Annual Mean Duration by District
    # ----------------------------------------------------
    ax2 = axes[0, 1]
    district_data = df_clean.pivot_table(index="intake_year", columns="district", values="duration_days", aggfunc="mean")

    district_colors = {
        "Ash Hill": "#2b5c8f",
        "Calder Central": "#1b9e77",
        "Northgate": "#7570b3",
        "Weybridge": "#d62728"  # Distinct red color for Weybridge bottleneck
    }

    for district in district_data.columns:
        is_weybridge = (district == "Weybridge")
        lw = 3.2 if is_weybridge else 1.8
        ls = "-" if is_weybridge else "--"
        alpha = 1.0 if is_weybridge else 0.85
        color = district_colors.get(district, "#333333")

        ax2.plot(
            district_data.index, district_data[district],
            marker="o" if is_weybridge else "s", markersize=7 if is_weybridge else 5,
            label=f"{district}{' (Bottleneck)' if is_weybridge else ''}",
            color=color, linewidth=lw, linestyle=ls, alpha=alpha
        )

        # Annotate last point for clarity
        last_val = district_data[district].iloc[-1]
        ax2.annotate(f"{last_val:.1f}d", (2025, last_val), textcoords="offset points", xytext=(8, -3), ha="left", fontsize=9, fontweight="bold" if is_weybridge else "normal", color=color)

    ax2.set_title("Panel 2: Mean Duration Trends by District (Weybridge Highlighted)", fontweight="bold", pad=12)
    ax2.set_xlabel("Intake Year", fontweight="bold")
    ax2.set_ylabel("Mean Duration (Days)", fontweight="bold")
    ax2.set_xticks([2023, 2024, 2025])
    ax2.set_xlim(2022.9, 2025.4)
    ax2.legend(loc="upper left", frameon=True, facecolor="white", framealpha=0.9)
    ax2.grid(True, linestyle="--", alpha=0.5)

    # ----------------------------------------------------
    # Panel 3 (Bottom-Left): Weybridge Category Comparison (2023 vs 2025)
    # ----------------------------------------------------
    ax3 = axes[1, 0]
    weybridge_df = df_clean[(df_clean["district"] == "Weybridge") & (df_clean["intake_year"].isin([2023, 2025]))]
    weybridge_cat = weybridge_df.pivot_table(index="category", columns="intake_year", values="duration_days", aggfunc="mean")

    categories_order = ["Standard", "Complex", "Expedited", "Review", "Appeal"]
    weybridge_cat = weybridge_cat.reindex(categories_order)

    # Plot grouped bar chart
    weybridge_cat.plot(kind="bar", ax=ax3, width=0.7, color=["#4c72b0", "#d62728"], edgecolor="black", linewidth=0.8)

    # Add numeric labels on top of bars
    for container in ax3.containers:
        ax3.bar_label(container, fmt="%.1fd", padding=3, fontsize=8.5, fontweight="bold")

    ax3.set_title("Panel 3: Weybridge Duration Surge by Category (2023 vs. 2025)", fontweight="bold", pad=12)
    ax3.set_xlabel("Standardized Category", fontweight="bold")
    ax3.set_ylabel("Mean Duration (Days)", fontweight="bold")
    ax3.set_xticklabels(categories_order, rotation=0, fontweight="bold")
    ax3.legend(["2023", "2025"], title="Intake Year", loc="upper left", frameon=True, facecolor="white", framealpha=0.9)
    ax3.set_ylim(0, 165)
    ax3.grid(True, linestyle="--", alpha=0.5, axis="y")

    # ----------------------------------------------------
    # Panel 4 (Bottom-Right): Priority Distribution in Raw Data
    # ----------------------------------------------------
    ax4 = axes[1, 1]
    df_raw_dates = df_raw.copy()
    df_raw_dates["intake_year"] = pd.to_datetime(df_raw_dates["intake_date"], format="mixed", errors="coerce").dt.year
    df_raw_dates["priority_clean"] = df_raw_dates["priority"].fillna("Missing")

    priority_pct = pd.crosstab(df_raw_dates["intake_year"], df_raw_dates["priority_clean"], normalize="index") * 100
    priority_order = ["Missing", "Low", "Medium", "High"]
    priority_pct = priority_pct.reindex(columns=priority_order)

    # Custom color palette for priority levels (Missing grey, Low light blue, Medium blue, High dark blue)
    priority_colors = ["#9e9e9e", "#9ecae1", "#3182bd", "#08519c"]
    priority_pct.plot(kind="bar", stacked=True, ax=ax4, color=priority_colors, edgecolor="black", linewidth=0.8, width=0.55)

    # Annotate percentage labels inside bars
    for c_idx, col in enumerate(priority_pct.columns):
        for r_idx, (year, row) in enumerate(priority_pct.iterrows()):
            val = row[col]
            if val >= 5:  # Only annotate segments >= 5% for clarity
                # Calculate y position for text label
                bottom = priority_pct.iloc[r_idx, :c_idx].sum()
                y_pos = bottom + val / 2.0
                text_color = "white" if col in ["Medium", "High"] else "black"
                ax4.text(r_idx, y_pos, f"{val:.1f}%", ha="center", va="center", color=text_color, fontsize=9, fontweight="bold")

    ax4.set_title("Panel 4: Priority Data Availability across Intake Years (Raw Export)", fontweight="bold", pad=12)
    ax4.set_xlabel("Intake Year", fontweight="bold")
    ax4.set_ylabel("Percentage of Total Cases (%)", fontweight="bold")
    ax4.set_xticklabels([2023, 2024, 2025], rotation=0, fontweight="bold")
    ax4.legend(title="Priority Tier", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=True)
    ax4.set_ylim(0, 100)
    ax4.grid(True, linestyle="--", alpha=0.5, axis="y")

    # Tight layout and save figure at 300 DPI
    plt.tight_layout(rect=[0, 0, 0.98, 0.96])
    plt.savefig(output_image_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Publication-quality visualization successfully generated and saved to '{output_image_path}'.")


if __name__ == "__main__":
    create_visualizations()
