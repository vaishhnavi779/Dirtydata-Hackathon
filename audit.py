import pandas as pd

df = pd.read_csv("2/data pack/case-export-2023-2025.csv")

print("=== DISTRICT CHECK ===")
print(df['district'].value_counts())

print("\n=== CONTACT COUNT SUMMARY ===")
print(df['contact_count'].describe())

print("\n=== CASEWORKER COUNT ===")
print("Unique caseworkers:", df['caseworker_id'].nunique())