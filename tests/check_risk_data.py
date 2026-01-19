import pandas as pd
import os

# Get project root (two levels up from tests folder)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data_dir = os.path.join(project_root, 'data', 'synthetic')

# Load data
df = pd.read_csv(os.path.join(data_dir, 'shipments.csv'))
risks = pd.read_csv(os.path.join(data_dir, 'risks.csv'))

print('='*80)
print('CHECKING RISK DATA CONSISTENCY')
print('='*80)

# Get shipments with risk zones
sample = df[df['Risk_Zone'].notna()].head(5)

print('\nSample shipments with risk zones:')
print(sample[['ShipmentID', 'Risk_Zone', 'Risk_Factor_Log']].to_string(index=False))

print('\n' + '='*80)
print('Corresponding risks data from risks.csv:')
print('='*80)
for rz in sample['Risk_Zone'].unique():
    risk_info = risks[risks['RiskID']==rz][['RiskID', 'Type', 'Risk_Factor']]
    print(f"\n{risk_info.to_string(index=False)}")

print('\n' + '='*80)
print('ANALYSIS:')
print('='*80)
print('\nRisk_Type (from risks.csv Type column) vs Risk_Factor_Log (from shipments.csv):')
for idx, row in sample.iterrows():
    risk_zone = row['Risk_Zone']
    risk_factor_log = row['Risk_Factor_Log']

    risk_info = risks[risks['RiskID']==risk_zone].iloc[0]
    risk_type = risk_info['Type']
    risk_factor = risk_info['Risk_Factor']

    print(f"\nShipment {row['ShipmentID']}:")
    print(f"  Risk Zone: {risk_zone}")
    print(f"  Risk_Type (from risks.csv): {risk_type}")
    print(f"  Risk_Factor_Log (from shipments.csv): {risk_factor_log}")
    print(f"  Risk_Factor (from risks.csv): {risk_factor}")
    print(f"  Match? {risk_factor_log == risk_factor}")
