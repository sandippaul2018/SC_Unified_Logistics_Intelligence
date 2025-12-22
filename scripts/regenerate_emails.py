"""
Quick script to regenerate emails based on actual at-risk shipments
"""

import pandas as pd
import os
from datetime import datetime
import random

SHIPMENTS_CSV = "data/synthetic/shipments.csv"
EMAIL_DIR = "data/documents/emails"

EMAIL_SENDERS = [
    "carrier_ops@logistics.com",
    "fleet_management@oceanfreight.com",
    "operations@globalshipping.com",
    "dispatch@maritimetrans.com"
]

EMAIL_RECIPIENTS = [
    "internal_support@titanium_goods.com",
    "logistics_team@titanium_goods.com",
    "supply_chain@titanium_goods.com"
]

DELAY_EXPLANATIONS = {
    "Customs Hold": "The shipment has been flagged for additional customs inspection at the port. Documentation discrepancies have been identified and are being resolved with customs authorities.",
    "Hurricane Warning": "Due to Category 4 Hurricane approaching the shipping lane, the vessel has been diverted to a safe harbor. We are monitoring weather conditions closely and will resume transit once cleared.",
    "Port Strike": "Ongoing dockworkers strike at the destination port has caused severe delays in berthing and unloading operations. We are exploring alternative ports and working with labor unions.",
    "Rerouted via AI": "Due to detected risk factors in the original route, our AI system recommended an alternative route which has been approved and implemented. The shipment is now proceeding via the optimized path."
}

def generate_email_body(shipment_id, carrier, route, risk_factor, eta_original, eta_current):
    """Generate email body content."""
    
    sender = random.choice(EMAIL_SENDERS)
    recipient = random.choice(EMAIL_RECIPIENTS)
    
    explanation = DELAY_EXPLANATIONS.get(risk_factor, "Unforeseen circumstances have caused a delay in transit.")
    
    email = f"""From: {sender}
To: {recipient}
Subject: URGENT: Delay Update for Shipment {shipment_id}
Date: {datetime.now().strftime("%B %d, %Y %I:%M %p")}

Dear Logistics Team,

We regret to inform you that shipment {shipment_id} has encountered a delay during transit.

SHIPMENT DETAILS:
----------------
Shipment ID: {shipment_id}
Carrier: {carrier}
Route: {route}
Original ETA: {eta_original}
Updated ETA: {eta_current}

REASON FOR DELAY:
-----------------
{explanation}

ACTIONS TAKEN:
--------------
1. Immediate notification sent to all stakeholders
2. Alternative routing options being evaluated
3. Real-time monitoring activated for this shipment
4. Daily status updates scheduled until resolution
5. Compensation assessment initiated per service level agreement

NEXT STEPS:
-----------
Our operations team is in constant communication with the carrier. We will provide the next update within 24 hours or sooner if significant developments occur.

For urgent queries, please contact our emergency hotline: +1-555-LOGISTICS

We apologize for any inconvenience this may cause and appreciate your patience.

Best regards,
Operations Team
Global Logistics Network
"""
    
    return email


def main():
    print("=" * 70)
    print("REGENERATING EMAIL THREADS")
    print("=" * 70)
    
    # Load shipments
    shipments_df = pd.read_csv(SHIPMENTS_CSV)
    print(f"Loaded {len(shipments_df)} shipments")
    
    # Clear old emails
    print("\nClearing old email files...")
    if os.path.exists(EMAIL_DIR):
        removed = 0
        for filename in os.listdir(EMAIL_DIR):
            if filename.startswith("email_") and filename.endswith(".txt"):
                filepath = os.path.join(EMAIL_DIR, filename)
                os.remove(filepath)
                removed += 1
        print(f"Removed {removed} old email files")
    
    # Filter at-risk shipments
    at_risk = shipments_df[shipments_df['Risk_Zone'].notna()].copy()
    print(f"\nFound {len(at_risk)} shipments with risk zones")
    
    # Generate emails
    print("\nGenerating new emails...")
    email_count = 0
    
    for idx, ship in at_risk.iterrows():
        shipment_id = ship['ShipmentID']
        carrier = ship['Carrier']
        route = f"{ship['Source']} -> {ship['Destination']}"
        
        risk_factor = ship['Risk_Factor_Log'] if pd.notna(ship['Risk_Factor_Log']) else "Unknown Delay"
        if ship['Status'] == 'Rerouted' and risk_factor == 'Rerouted via AI':
            risk_factor = "Rerouted via AI"
        
        eta_original = ship['ETA_Original']
        eta_current = ship['ETA_Current']
        
        # Generate email content
        email_content = generate_email_body(
            shipment_id, carrier, route, risk_factor, eta_original, eta_current
        )
        
        # Create filename
        risk_slug = risk_factor.lower().replace(" ", "_")
        filename = f"email_{shipment_id}_{risk_slug}.txt"
        filepath = os.path.join(EMAIL_DIR, filename)
        
        # Write email to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(email_content)
        
        email_count += 1
        print(f"  Created: {filename}")
    
    print(f"\n{'=' * 70}")
    print(f"SUCCESS: Generated {email_count} email threads")
    print(f"All emails match current at-risk shipments in CSV")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
