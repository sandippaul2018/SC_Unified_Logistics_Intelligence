import pandas as pd

df = pd.read_csv('data/synthetic/shipments.csv')

# Check normal shipments
normal = df[df['Status'] == 'In-Transit'].head(3)

print("Normal shipments Risk_Factor_Log values:")
for idx, row in normal.iterrows():
    value = row['Risk_Factor_Log']
    print(f"  {row['ShipmentID']}: '{value}' | Type: {type(value)} | Is NaN: {pd.isna(value)}")

print(f"\nTotal In-Transit shipments: {len(df[df['Status'] == 'In-Transit'])}")
print(f"In-Transit with NaN Risk_Factor_Log: {df[(df['Status'] == 'In-Transit') & (pd.isna(df['Risk_Factor_Log']))].shape[0]}")
