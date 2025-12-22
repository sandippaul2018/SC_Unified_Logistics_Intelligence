# Green Logistics Quick Reference Guide

## 🎯 What Was Added

### New Columns in shipments.csv

| Column Name | Type | Range/Values | Description |
|------------|------|--------------|-------------|
| **Transport_Mode** | String | Sea, Road, Air | Mode of transportation |
| **Weight_Kg** | Integer | 1,000 - 25,000 | Shipment weight in kilograms |
| **CO2_Emissions_Kg** | Float | Calculated | CO2 emissions in kilograms |

---

## 📊 Key Statistics

### Transport Mode Distribution
- **Sea:** 60% of shipments (lowest emissions)
- **Road:** 30% of shipments (medium emissions)
- **Air:** 10% of shipments (highest emissions)

### Emission Factors
- **Sea:** 0.01 kg CO2 per ton-km (most eco-friendly)
- **Road:** 0.06 kg CO2 per ton-km
- **Air:** 0.50 kg CO2 per ton-km (50x more than sea!)

### CO2 Impact by Mode
```
Air:  9% of shipments → 67% of total CO2 emissions
Road: 31% of shipments → 25% of total CO2 emissions
Sea:  60% of shipments → 8% of total CO2 emissions
```

---

## 🔧 How to Use

### Generate New Data
```bash
python src/utils/data_generator.py
```

**Output:**
- `data/synthetic/shipments.csv` (500 rows, **20 columns**)
- `data/synthetic/orders.csv` (750 rows)
- `data/synthetic/risks.csv` (3 rows)

### Validate Green Features
```bash
python tests/validate_green_logistics.py
```

### Run Full Test Suite
```bash
python tests/test_application.py
python tests/test_final_integration.py
```

---

## 📈 Sample Queries

### Find High-Emission Shipments
```python
import pandas as pd
df = pd.read_csv('data/synthetic/shipments.csv')

# Air freight with high CO2
high_emission = df[
    (df['Transport_Mode'] == 'Air') & 
    (df['CO2_Emissions_Kg'] > 50000)
]
```

### Analyze Delayed High-CO2 Shipments
```python
critical = df[
    (df['Status'] == 'Delayed') & 
    (df['CO2_Emissions_Kg'] > 5000)
].sort_values('CO2_Emissions_Kg', ascending=False)
```

### Calculate CO2 by Customer
```python
orders = pd.read_csv('data/synthetic/orders.csv')
merged = df.merge(orders, on='ShipmentID')

customer_co2 = merged.groupby('CustomerName').agg({
    'CO2_Emissions_Kg': 'sum',
    'ShipmentID': 'count'
})
```

---

## 🌱 Business Use Cases

### 1. Sustainability Reporting
- Track total carbon footprint
- Monitor emissions by transport mode
- Generate ESG compliance reports

### 2. Route Optimization
- Identify high-emission routes
- Suggest modal shift opportunities
- Calculate carbon savings

### 3. Customer Analytics
```python
# Titanium Consumer Goods CO2 footprint
titanium = df[df['ShipmentID'].str.contains('TCG')]
print(f"Titanium CO2: {titanium['CO2_Emissions_Kg'].sum():,.2f} kg")
```

### 4. Cost-Benefit Analysis
```python
# Compare air vs sea freight
air_cost = df[df['Transport_Mode'] == 'Air']['CO2_Emissions_Kg'].mean()
sea_cost = df[df['Transport_Mode'] == 'Sea']['CO2_Emissions_Kg'].mean()
savings_pct = ((air_cost - sea_cost) / air_cost) * 100
print(f"Switching to sea saves {savings_pct:.1f}% CO2")
```

---

## 🔍 Data Schema

### Complete shipments.csv Schema (20 columns)

```
1.  ShipmentID          - Unique identifier
2.  Carrier             - Shipping company
3.  Status              - In-Transit, Delayed, Delivered, Rerouted
4.  Source              - Origin location
5.  Destination         - Destination location
6.  Source_Lat          - Origin latitude
7.  Source_Long         - Origin longitude
8.  Dest_Lat            - Destination latitude
9.  Dest_Long           - Destination longitude
10. Current_Lat         - Current latitude
11. Current_Long        - Current longitude
12. Progress_Pct        - Progress percentage (0-100)
13. Start_Date          - Shipment start timestamp
14. ETA_Original        - Original estimated arrival
15. ETA_Current         - Current estimated arrival
16. Risk_Zone           - Risk zone ID (if affected)
17. Risk_Factor_Log     - Reason for delay
18. Transport_Mode      - NEW: Sea, Road, Air
19. Weight_Kg           - NEW: 1,000 - 25,000 kg
20. CO2_Emissions_Kg    - NEW: Calculated emissions
```

---

## ✅ Validation Checklist

- [x] All 500 shipments generated
- [x] Transport modes match probabilities (60/30/10)
- [x] Weights in range 1,000-25,000 kg
- [x] CO2 calculations mathematically correct
- [x] Titanium Consumer Goods preserved (25 shipments)
- [x] Risk zones working (15 delayed shipments)
- [x] Future dates valid (all In-Transit have future ETAs)
- [x] No null values in new columns
- [x] All existing tests passing
- [x] CSV files properly formatted

---

## 🎓 Formula Reference

### CO2 Emissions Calculation
```
CO2 = Distance_km × (Weight_kg ÷ 1000) × Emission_Factor

where:
- Distance_km = Haversine distance between source and destination
- Weight_kg = Random weight (1,000-25,000)
- Emission_Factor = 0.01 (Sea), 0.06 (Road), 0.50 (Air)
```

### Haversine Distance Formula
```python
R = 6371  # Earth radius in km
Δlat = lat2 - lat1
Δlon = lon2 - lon1

a = sin²(Δlat/2) + cos(lat1) × cos(lat2) × sin²(Δlon/2)
c = 2 × atan2(√a, √(1-a))
distance = R × c
```

---

## 🚀 Production Deployment

### Before Deployment
1. ✅ Run all validation tests
2. ✅ Check data quality
3. ✅ Verify 500 rows generated
4. ✅ Confirm no null values

### Deploy
```bash
streamlit run app.py
```

### Monitor
- Check dashboard loads
- Verify filters work
- Validate Titanium data displays
- Confirm green metrics visible

---

## 📞 Support

**Documentation:** See `docs/GREEN_LOGISTICS_UPGRADE_COMPLETE.md`  
**Tests:** Run `tests/test_final_integration.py`  
**Validation:** Run `tests/validate_green_logistics.py`

---

**Last Updated:** December 22, 2025  
**Status:** Production Ready ✅
