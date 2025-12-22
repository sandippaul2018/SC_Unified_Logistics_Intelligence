"""
Test the updated data generator for date consistency
"""

import sys
sys.path.append('.')

from src.utils.data_generator import generate_shipments
from datetime import datetime
import pandas as pd

print("=" * 70)
print("TESTING FUTURE CONSISTENCY FIX")
print("=" * 70)

# Reference date
now = datetime.now()
print(f"\nReference Date (Today): {now.strftime('%Y-%m-%d %H:%M:%S')}")

# Generate test data (small sample)
print("\nGenerating 100 test shipments...")
df = generate_shipments(num_shipments=100)

print(f"✅ Generated {len(df)} shipments")

# Convert date columns to datetime
df['Start_Date'] = pd.to_datetime(df['Start_Date'])
df['ETA_Original'] = pd.to_datetime(df['ETA_Original'])
df['ETA_Current'] = pd.to_datetime(df['ETA_Current'])

print("\n" + "=" * 70)
print("VALIDATION CHECKS")
print("=" * 70)

# Check 1: In-Transit shipments must have future ETAs
print("\n1. IN-TRANSIT SHIPMENTS (Future ETA Check):")
print("-" * 70)
in_transit = df[df['Status'] == 'In-Transit']
print(f"   Total In-Transit: {len(in_transit)}")

if len(in_transit) > 0:
    # Check if any have past ETAs
    past_etas = in_transit[in_transit['ETA_Original'] < now]
    
    if len(past_etas) == 0:
        print(f"   ✅ PASS: All {len(in_transit)} In-Transit have FUTURE ETAs")
        
        # Show sample
        sample = in_transit.head(3)
        print("\n   Sample In-Transit shipments:")
        for _, row in sample.iterrows():
            hours_until_eta = (row['ETA_Original'] - now).total_seconds() / 3600
            print(f"      {row['ShipmentID']}: ETA in {hours_until_eta:.1f} hours ({row['ETA_Original']})")
    else:
        print(f"   ❌ FAIL: {len(past_etas)} In-Transit have PAST ETAs!")
        for _, row in past_etas.iterrows():
            print(f"      {row['ShipmentID']}: {row['ETA_Original']} (PAST!)")
else:
    print("   ⚠️  No In-Transit shipments to check")

# Check 2: Delivered shipments should have past dates
print("\n2. DELIVERED SHIPMENTS (Past Date Check):")
print("-" * 70)
delivered = df[df['Status'] == 'Delivered']
print(f"   Total Delivered: {len(delivered)}")

if len(delivered) > 0:
    past_completions = delivered[delivered['ETA_Current'] < now]
    
    if len(past_completions) == len(delivered):
        print(f"   ✅ PASS: All {len(delivered)} Delivered have PAST completion dates")
        
        # Show sample
        sample = delivered.head(3)
        print("\n   Sample Delivered shipments:")
        for _, row in sample.iterrows():
            days_ago = (now - row['ETA_Current']).days
            print(f"      {row['ShipmentID']}: Completed {days_ago} days ago")
    else:
        future_count = len(delivered) - len(past_completions)
        print(f"   ⚠️  WARNING: {future_count} Delivered have future dates (unusual)")

# Check 3: Delayed shipments logic
print("\n3. DELAYED SHIPMENTS (Delay Logic Check):")
print("-" * 70)
delayed = df[df['Status'] == 'Delayed']
print(f"   Total Delayed: {len(delayed)}")

if len(delayed) > 0:
    # Check that ETA_Current > ETA_Original
    proper_delays = delayed[delayed['ETA_Current'] > delayed['ETA_Original']]
    
    if len(proper_delays) == len(delayed):
        print(f"   ✅ PASS: All {len(delayed)} Delayed have ETA_Current > ETA_Original")
        
        # Show delay statistics
        delays_in_hours = (delayed['ETA_Current'] - delayed['ETA_Original']).dt.total_seconds() / 3600
        avg_delay = delays_in_hours.mean()
        min_delay = delays_in_hours.min()
        max_delay = delays_in_hours.max()
        
        print(f"\n   Delay statistics:")
        print(f"      Average delay: {avg_delay:.1f} hours")
        print(f"      Min delay: {min_delay:.1f} hours")
        print(f"      Max delay: {max_delay:.1f} hours")
        
        # Sample
        sample = delayed.head(3)
        print("\n   Sample Delayed shipments:")
        for _, row in sample.iterrows():
            delay_hrs = (row['ETA_Current'] - row['ETA_Original']).total_seconds() / 3600
            print(f"      {row['ShipmentID']}: Delayed by {delay_hrs:.1f} hours (Risk: {row['Risk_Factor_Log']})")
    else:
        invalid = len(delayed) - len(proper_delays)
        print(f"   ❌ FAIL: {invalid} Delayed shipments have invalid delay logic")

# Check 4: Start dates logic
print("\n4. START DATE LOGIC:")
print("-" * 70)
in_transit_check = df[df['Status'] == 'In-Transit']
if len(in_transit_check) > 0:
    # Start should be in past for in-transit
    past_starts = in_transit_check[in_transit_check['Start_Date'] < now]
    
    if len(past_starts) == len(in_transit_check):
        print(f"   ✅ PASS: All In-Transit have Start_Date in the past")
    else:
        future_starts = len(in_transit_check) - len(past_starts)
        print(f"   ❌ FAIL: {future_starts} In-Transit have future start dates")

# Summary statistics
print("\n" + "=" * 70)
print("DATA SUMMARY")
print("=" * 70)
print(f"\nStatus distribution:")
status_counts = df['Status'].value_counts()
for status, count in status_counts.items():
    pct = (count / len(df)) * 100
    print(f"   {status}: {count} ({pct:.1f}%)")

print(f"\nRisk zone assignments:")
risk_counts = df[df['Risk_Zone'].notna()]['Risk_Zone'].value_counts()
for risk, count in risk_counts.items():
    print(f"   {risk}: {count} shipments")

# Final verdict
print("\n" + "=" * 70)
print("FINAL VERDICT")
print("=" * 70)

# Count passes
in_transit_valid = len(in_transit) == 0 or len(in_transit[in_transit['ETA_Original'] < now]) == 0
delivered_valid = len(delivered) == 0 or len(delivered[delivered['ETA_Current'] < now]) == len(delivered)
delayed_valid = len(delayed) == 0 or len(delayed[delayed['ETA_Current'] > delayed['ETA_Original']]) == len(delayed)

all_checks = [in_transit_valid, delivered_valid, delayed_valid]

if all(all_checks):
    print("\n✅ SUCCESS: All date consistency checks PASSED!")
    print("\nKey improvements:")
    print("   • In-Transit shipments now have FUTURE ETAs")
    print("   • Delivered shipments correctly in the past")
    print("   • Delayed shipments have proper delay logic")
    print("   • No broken dashboard dates")
    print("\n✅ Ready to regenerate production data!")
else:
    print("\n❌ FAIL: Some checks did not pass")
    print("   Review the failures above")

print("=" * 70)
