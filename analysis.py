import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set visual styling
sns.set_theme(style="whitegrid")
plt.rcParams.update({"font.size": 10, "figure.autolayout": True})

# 1. Load and Clean Data
df_raw = pd.read_csv("2/data pack/case-export-2023-2025.csv")
df = df_raw.copy()
df['norm_case_id'] = df['case_id'].str.strip().str.upper()
df = df.drop_duplicates(subset=['norm_case_id'], keep='first').copy()

df['intake_dt'] = pd.to_datetime(df['intake_date'], format='mixed', errors='coerce')
df['closure_dt'] = pd.to_datetime(df['closure_date'], format='mixed', errors='coerce')
df['intake_year'] = df['intake_dt'].dt.year

def standardize_category(val):
    val_str = str(val).strip().lower()
    if any(k in val_str for k in ['std', 'standard', 'routine', 'normal']):
        return 'Standard'
    elif any(k in val_str for k in ['cmplx', 'complex', 'multi-agency', 'complicated']):
        return 'Complex'
    elif any(k in val_str for k in ['exp', 'rush', 'fast track', 'urgent']):
        return 'Expedited'
    elif any(k in val_str for k in ['rev', 'review', 'annual']):
        return 'Review'
    elif any(k in val_str for k in ['app', 'appeal', 'panel']):
        return 'Appeal'
    return 'Other'

df['clean_category'] = df['category'].apply(standardize_category)
df['duration_days'] = (df['closure_dt'] - df['intake_dt']).dt.days

valid_closed = df[(df['status'] == 'Closed') & (df['duration_days'] >= 0)].copy()

# 2. Build 2x2 Plot Figure
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1: Question 1 - Macro Duration Drift (Mean vs Median)
q1_data = valid_closed.groupby('intake_year')['duration_days'].agg(['mean', 'median']).reset_index()
axes[0, 0].plot(q1_data['intake_year'], q1_data['mean'], marker='o', color='#2b5c8f', linewidth=2.5, label='Mean Duration')
axes[0, 0].plot(q1_data['intake_year'], q1_data['median'], marker='s', color='#d95f02', linewidth=2.5, linestyle='--', label='Median Duration')
axes[0, 0].set_title("Q1: Macro Closure Duration Trend (2023–2025)", fontweight='bold')
axes[0, 0].set_xlabel("Intake Year")
axes[0, 0].set_ylabel("Duration (Days)")
axes[0, 0].set_xticks([2023, 2024, 2025])
axes[0, 0].legend()

# Plot 2: Question 2A - District Trends (Weybridge Bottleneck)
district_data = valid_closed.pivot_table(index='intake_year', columns='district', values='duration_days', aggfunc='mean')
district_colors = {'Ash Hill': '#7570b3', 'Calder Central': '#1b9e77', 'Northgate': '#e7298a', 'Weybridge': '#e41a1c'}
for district in district_data.columns:
    axes[0, 1].plot(district_data.index, district_data[district], marker='o', label=district, color=district_colors.get(district, None), linewidth=2.5 if district == 'Weybridge' else 1.5)
axes[0, 1].set_title("Q2: Mean Duration by District (Weybridge Outlier)", fontweight='bold')
axes[0, 1].set_xlabel("Intake Year")
axes[0, 1].set_ylabel("Mean Duration (Days)")
axes[0, 1].set_xticks([2023, 2024, 2025])
axes[0, 1].legend()

# Plot 3: Question 2B - Weybridge Surge by Category
weybridge_cat = valid_closed[valid_closed['district'] == 'Weybridge'].pivot_table(
    index='clean_category', columns='intake_year', values='duration_days', aggfunc='mean'
)
weybridge_cat[[2023, 2025]].plot(kind='bar', ax=axes[1, 0], color=['#a6bddb', '#e41a1c'])
axes[1, 0].set_title("Q2 Deep Dive: Weybridge Surge (2023 vs 2025)", fontweight='bold')
axes[1, 0].set_xlabel("Category")
axes[1, 0].set_ylabel("Mean Duration (Days)")
axes[1, 0].tick_params(axis='x', rotation=30)
axes[1, 0].legend(["2023", "2025"])

# Plot 4: Question 3 - Priority Availability (The Missing Baseline)
priority_counts = pd.crosstab(df['intake_year'], df['priority'].fillna('Missing'), normalize='index') * 100
priority_counts = priority_counts.reindex(columns=['Missing', 'Low', 'Medium', 'High'])
priority_counts.plot(kind='bar', stacked=True, ax=axes[1, 1], colormap='Blues_r', edgecolor='black')
axes[1, 1].set_title("Q3: Priority Availability (100% Missing in 2023)", fontweight='bold')
axes[1, 1].set_xlabel("Intake Year")
axes[1, 1].set_ylabel("Percentage (%)")
axes[1, 1].tick_params(axis='x', rotation=0)
axes[1, 1].legend(title="Priority Tier", bbox_to_anchor=(1.02, 1), loc='upper left')

plt.tight_layout()
plt.savefig("analysis_visualizations.png", dpi=300)
plt.show()

print("Visualization saved as 'analysis_visualizations.png'.")