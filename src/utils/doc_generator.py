"""
Document Generator for RAG System
==================================
Generates unstructured text data (emails and SOPs) based on real shipment data.

Author: Senior Python Developer
Date: December 17, 2025

Purpose:
- Create email threads for delayed shipments
- Generate SOP (Standard Operating Procedure) documents
- All documents reference real ShipmentIDs from shipments.csv
"""

import pandas as pd
import os
from datetime import datetime, timedelta
import random


# ===================================================================
# CONFIGURATION
# ===================================================================

SHIPMENTS_CSV = "data/synthetic/shipments.csv"
OUTPUT_DIR = "data/documents"
EMAIL_DIR = os.path.join(OUTPUT_DIR, "emails")
SOP_DIR = os.path.join(OUTPUT_DIR, "sops")


# ===================================================================
# EMAIL TEMPLATES AND DATA
# ===================================================================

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
    "Engine Failure": "The vessel experienced mechanical issues with the main engine. Emergency repairs are being conducted by our engineering team. Parts have been airlifted to the current location.",
    "Documentation Error": "Critical shipping documentation contains errors that must be corrected before customs clearance. Our compliance team is working with the shipper to resolve discrepancies.",
    "Border Hold": "The shipment has been detained at the border crossing due to regulatory compliance verification. Additional permits are being obtained from local authorities.",
    "Mechanical Breakdown": "Unexpected mechanical failure of the vessel's propulsion system. The ship is currently anchored while awaiting specialized repair equipment.",
    "Crew Change Delay": "Mandatory crew rotation has been delayed due to visa processing issues. Replacement crew members are being expedited through immigration.",
    "Fuel Supply Issue": "Fuel bunkering operations were delayed due to supplier logistics issues. Alternative fuel arrangements are being made at the next port.",
    "Weather Deviation": "Severe weather conditions have forced the vessel to take an alternative, longer route to ensure crew safety and cargo integrity.",
    "Port Congestion": "Unprecedented congestion at the destination port has extended waiting times for berth allocation. We are exploring priority berthing options."
}


# ===================================================================
# SOP CONTENT
# ===================================================================

SOP_DOCUMENTS = {
    "policy_hazardous_weather.txt": """
STANDARD OPERATING PROCEDURE: HAZARDOUS WEATHER PROTOCOLS
=========================================================

Document ID: SOP-WEATHER-001
Version: 3.2
Effective Date: January 1, 2025
Last Updated: December 15, 2025

PURPOSE:
This SOP establishes protocols for vessel operations during hazardous weather conditions
to ensure crew safety, cargo integrity, and compliance with international maritime regulations.

SCOPE:
Applies to all vessels operated by our logistics network, including container ships,
bulk carriers, and specialized cargo vessels.

DEFINITIONS:
- Category 4 Hurricane: Wind speeds 130-156 mph (209-251 km/h)
- Tropical Storm: Wind speeds 39-73 mph (63-118 km/h)
- Severe Weather Advisory: Official warning issued by meteorological authorities

PROCEDURES:

1. HURRICANE RESPONSE (Category 3-5):
   - All vessels must reroute at least 200 nautical miles from the projected hurricane path
   - If within 500 miles of a Category 4+ hurricane, seek nearest safe harbor immediately
   - Maintain continuous communication with fleet operations center every 4 hours
   - Secure all cargo and deck equipment according to heavy weather protocol
   - Ballast tanks must be adjusted to optimal stability configuration

2. TROPICAL STORM RESPONSE:
   - Reduce speed to safe maneuvering velocity (typically 8-12 knots)
   - Alter course to avoid storm center, maintaining 100+ nautical miles distance
   - Update ETA estimates and notify all stakeholders of delay
   - Conduct hourly weather monitoring and assessment

3. COMMUNICATION PROTOCOLS:
   - Immediate notification to Operations Center when weather advisory is received
   - Update customers within 2 hours of any route deviation
   - Daily status reports during extended weather delays
   - Post-storm damage assessment and reporting within 6 hours of weather clearing

4. CARGO PROTECTION:
   - Double-lash all containers and secure loose items
   - Climate-controlled cargo must maintain temperature logs throughout deviation
   - Hazardous materials must be inspected before and after weather event
   - Document any cargo damage with timestamped photos

5. CREW SAFETY:
   - All personnel must wear appropriate safety equipment during heavy weather
   - Non-essential crew confined to quarters during severe conditions
   - Emergency drills conducted within 24 hours of weather advisory
   - Medical supplies and emergency equipment verified and accessible

ESCALATION:
- Vessel Captain has final authority on all weather-related decisions
- Fleet Operations Manager must approve all route deviations exceeding 100 nautical miles
- Executive notification required for weather delays exceeding 48 hours

COMPLIANCE:
Failure to follow these procedures may result in:
- Disciplinary action for vessel crew
- Insurance claim denial
- Regulatory penalties from maritime authorities

For questions or clarifications, contact:
Fleet Safety Department: safety@logistics.com
Operations Center: +1-555-0100 (24/7)
""",

    "policy_port_strikes.txt": """
STANDARD OPERATING PROCEDURE: PORT STRIKE CONTINGENCY
=====================================================

Document ID: SOP-LABOR-002
Version: 2.1
Effective Date: March 1, 2025
Last Updated: November 20, 2025

PURPOSE:
Establish protocols for managing shipments during port labor disputes, strikes,
and work stoppages to minimize customer impact and maintain supply chain continuity.

SCOPE:
Applies to all shipments destined for ports experiencing labor disputes or strikes.

STRIKE RESPONSE LEVELS:

LEVEL 1 - LABOR NEGOTIATION (Pre-Strike):
- Monitor labor union negotiations daily
- Identify alternative ports within 500-mile radius
- Notify premium customers (Titanium tier) of potential delays
- Prepare contingency routing plans
- Increase communication frequency with port authorities

LEVEL 2 - STRIKE DECLARED (Work Stoppage Active):
- Immediately freeze new bookings to affected port
- Reroute in-transit vessels to pre-identified alternative ports
- Negotiate priority berthing at alternative facilities
- Arrange ground transportation for cargo rerouting
- Update all customers within 4 hours of strike confirmation

LEVEL 3 - EXTENDED STRIKE (Beyond 7 Days):
- Activate emergency logistics network
- Charter additional vessels if economically justified
- Negotiate premium fees for alternative port access
- Consider air freight for time-critical shipments
- Daily executive briefings on strike resolution progress

ALTERNATIVE PORT PROTOCOLS:

Primary Alternatives (Europe):
- If Rotterdam strike: Divert to Hamburg or Antwerp
- If Hamburg strike: Divert to Bremerhaven or Rotterdam
- Fuel cost differential absorbed up to 15% for premium customers

Primary Alternatives (Asia):
- If Singapore strike: Divert to Port Klang or Bangkok
- If Shanghai strike: Divert to Ningbo or Qingdao

CUSTOMER COMMUNICATION:

Titanium Consumer Goods (Premium Tier):
- Immediate phone call notification
- Proactive rerouting without customer approval required
- Daily status updates via dedicated account manager
- Waive rerouting fees up to $5,000 per shipment

Standard Customers:
- Email notification within 8 hours
- Customer approval required for rerouting
- Standard communication schedule (every 48 hours)

FINANCIAL PROTOCOLS:
- Track all incremental costs related to strike rerouting
- Document justification for expense recovery
- Premium customers: 50% cost sharing on reasonable rerouting expenses
- Standard customers: 100% cost recovery per contract terms

RESOLUTION AND RECOVERY:
- Upon strike resolution, prioritize backlog clearing
- Titanium customers receive priority berthing
- Post-strike analysis within 72 hours
- Update contingency plans based on lessons learned

CONTACTS:
Port Relations: port_relations@logistics.com
Customer Care: support@logistics.com
Emergency Hotline: +1-555-0200 (24/7)
""",

    "policy_customs_compliance.txt": """
STANDARD OPERATING PROCEDURE: CUSTOMS COMPLIANCE AND HOLDS
==========================================================

Document ID: SOP-CUSTOMS-003
Version: 4.0
Effective Date: January 15, 2025
Last Updated: December 10, 2025

PURPOSE:
Define procedures for managing customs holds, inspections, and compliance issues
to expedite clearance and minimize delay impacts.

SCOPE:
All international shipments requiring customs clearance at ports of entry.

PRE-CLEARANCE REQUIREMENTS:

1. DOCUMENTATION CHECKLIST:
   - Commercial Invoice (3 copies, certified)
   - Bill of Lading (original and 2 copies)
   - Packing List (detailed item-level description)
   - Certificate of Origin (if preferential tariff claimed)
   - Import License (where applicable)
   - Safety Data Sheets (for hazardous materials)

2. ELECTRONIC FILING:
   - Submit customs declaration 72 hours before vessel arrival
   - Ensure Harmonized System (HS) codes are accurate
   - Declare actual cargo value (under-valuation triggers auto-hold)
   - Include complete shipper and consignee details

CUSTOMS HOLD RESPONSE:

LEVEL 1 - DOCUMENTATION REVIEW:
- Timeline: Typically resolved in 24-48 hours
- Action: Customs broker submits missing/corrected documents
- Communication: Update customer within 4 hours of hold notification

LEVEL 2 - PHYSICAL INSPECTION:
- Timeline: 3-5 business days
- Action: Coordinate inspection scheduling with customs
- Ensure cargo is accessible for inspection
- Inspector accompaniment by licensed customs broker
- Photo documentation of inspection process

LEVEL 3 - REGULATORY INVESTIGATION:
- Timeline: 7-14 days or longer
- Action: Engage legal counsel specializing in customs law
- Prepare detailed compliance reports
- Executive escalation to customer
- Consider duty payment under protest

COMMON HOLD REASONS AND RESOLUTIONS:

Valuation Disputes:
- Provide comparable transaction evidence
- Submit supplier invoices and payment records
- Engage licensed appraiser if necessary

HS Code Classification Issues:
- Request binding ruling from customs authority
- Provide technical product specifications
- Engage product classification specialist

Missing Documentation:
- Courier original documents via express service
- Obtain certified true copies if originals unavailable
- Notarization may be required

RED FLAGS TO AVOID:
- Inconsistent cargo descriptions across documents
- Under-declaration of cargo value by >10%
- Vague or generic product descriptions
- Missing required certifications (FDA, EPA, FCC, etc.)
- Incorrect country of origin declarations

EXPEDITED CLEARANCE PROGRAMS:

Trusted Trader Status:
- Maintain compliance history above 98%
- Reduced inspection rates (2% vs. 15% standard)
- Priority processing for members

Pre-Arrival Processing:
- Submit complete documentation 120 hours in advance
- Receive conditional clearance before vessel arrival
- Immediate release upon cargo availability

ESCALATION PROCEDURES:
- Customs holds >5 days: Notify Director of Compliance
- Customer impact >$10,000: Executive notification required
- Potential penalties: Immediate legal counsel engagement

COMPLIANCE CONTACTS:
Customs Broker: broker@customspartners.com
Legal Compliance: legal@logistics.com
Emergency Line: +1-555-0300 (24/7)
""",

    "policy_mechanical_failures.txt": """
STANDARD OPERATING PROCEDURE: VESSEL MECHANICAL FAILURE RESPONSE
================================================================

Document ID: SOP-MAINT-004
Version: 3.0
Effective Date: February 1, 2025
Last Updated: December 5, 2025

PURPOSE:
Establish response protocols for vessel mechanical failures to ensure crew safety,
cargo protection, and timely resolution with minimal customer impact.

SCOPE:
All vessels in our fleet, including owned and chartered vessels.

FAILURE CATEGORIES:

CRITICAL (Immediate Safety Risk):
- Main engine failure
- Steering mechanism failure
- Fire suppression system failure
- Hull breach or flooding
Response: Immediate anchor drop, distress signal, emergency towing

HIGH PRIORITY (Operational Impact):
- Auxiliary engine failure
- Cooling system malfunction
- Electrical power loss
- Refrigeration system failure (for temp-controlled cargo)
Response: Safe harbor within 24 hours, emergency repair mobilization

MEDIUM PRIORITY (Performance Degradation):
- Fuel efficiency issues
- Navigation equipment malfunction
- Communication system problems
Response: Scheduled repair at next port, continue voyage with redundant systems

RESPONSE PROCEDURES:

1. IMMEDIATE ACTIONS (First Hour):
   - Captain declares mechanical emergency to Operations Center
   - Assess crew safety and cargo integrity
   - Determine vessel capability (safe to continue or not)
   - Issue preliminary delay notification to affected customers
   - Activate emergency response team

2. ENGINEERING ASSESSMENT (Hours 2-6):
   - Chief Engineer provides detailed failure analysis
   - Estimate repair time and required parts/expertise
   - Identify nearest repair facility with required capabilities
   - Determine if at-sea repair is possible
   - Calculate revised ETA for all affected shipments

3. REPAIR MOBILIZATION (Hours 6-24):
   - Dispatch specialized engineers to vessel location
   - Arrange parts delivery via fastest means (air freight if critical)
   - Coordinate with port authorities for emergency berthing if needed
   - Establish repair timeline with vendor partners
   - Set up daily progress reporting

4. CUSTOMER MANAGEMENT:
   - Titanium customers: Phone call within 2 hours
   - All customers: Email notification within 4 hours
   - Provide alternative delivery options where feasible
   - Daily updates until vessel returns to normal operations
   - Compensation assessment per service level agreements

CARGO PROTECTION:

Temperature-Controlled Cargo:
- Activate backup refrigeration units immediately
- Monitor temperature logs every 30 minutes
- If temp cannot be maintained, arrange emergency transfer to nearby vessel
- Document all temperature excursions for insurance purposes

High-Value Cargo:
- Increased security measures during repair period
- 24/7 security team if repairs conducted at anchor
- Update cargo insurance provider within 12 hours

Hazardous Materials:
- Immediate notification to coast guard and port authorities
- Ensure hazmat containment systems remain functional
- Safety inspection by certified hazmat specialist

REPAIR VENDOR MANAGEMENT:

Pre-Approved Vendors (Global Network):
- 24/7 emergency response guarantee
- Pre-negotiated emergency service rates
- Mobile repair teams for at-sea service
- Guaranteed parts availability for common failures

Vendor Response Standards:
- Mobilization within 12 hours of notification
- Daily progress reports to Operations Center
- Quality assurance inspection before vessel departure
- 90-day warranty on all emergency repairs

COST MANAGEMENT:
- Emergency repairs: Approve up to $50,000 without executive sign-off
- Major repairs (>$50,000): CFO approval required within 6 hours
- Chartered vessel failures: Review charter party terms for liability
- Document all costs for insurance claim submission

POST-REPAIR PROCEDURES:
- Sea trial before resuming normal operations
- Complete incident report within 48 hours
- Root cause analysis for recurring failures
- Update preventive maintenance schedule
- Customer debrief and relationship management

PREVENTIVE MAINTENANCE:
- Monthly inspection of critical systems
- Quarterly full vessel maintenance shutdown
- Annual dry dock inspection and certification
- Real-time engine monitoring systems
- Predictive maintenance analytics

CONTACTS:
Fleet Engineering: engineering@logistics.com
Emergency Repair Dispatch: +1-555-0400 (24/7)
Insurance Claims: claims@maritimeinsurance.com
""",

    "policy_crew_management.txt": """
STANDARD OPERATING PROCEDURE: CREW MANAGEMENT AND ROTATION
==========================================================

Document ID: SOP-CREW-005
Version: 2.5
Effective Date: April 1, 2025
Last Updated: November 30, 2025

PURPOSE:
Define procedures for crew rotation, visa processing, and managing crew-related delays
to ensure regulatory compliance and operational continuity.

SCOPE:
All vessel crew members including officers, engineers, and deck crew.

CREW ROTATION POLICY:

Standard Rotation Schedules:
- Officers: 3 months on, 3 months off
- Engineers: 4 months on, 2 months off
- Deck Crew: 6 months on, 2 months off
- Maximum continuous service: 11 months (regulatory limit)

Advanced Planning:
- Crew rotation schedule published 90 days in advance
- Replacement crew identified 60 days before rotation
- Visa applications submitted 45 days before rotation
- Travel arrangements booked 30 days before rotation
- Overlap period: Minimum 48 hours for knowledge transfer

VISA PROCESSING PROTOCOLS:

High-Risk Visa Countries (Extended Processing):
- USA: 30-45 days
- Schengen Zone: 20-30 days
- Australia: 25-35 days
- UK: 20-25 days

Action: Submit applications at maximum lead time, maintain backup crew roster

Expedited Processing:
- Use premium visa services for critical rotations
- Maintain standing relationships with consulates
- Pre-approved seafarer visas where program exists
- Emergency visa hotline access

DELAY MANAGEMENT:

Crew Visa Delays:
- Level 1 (5-7 days late): Extend current crew contract, overtime compensation
- Level 2 (8-14 days late): Deploy backup crew from standby roster
- Level 3 (>14 days late): Reroute vessel to country with easier crew access

Medical Emergencies:
- Medical evacuation within 12 hours to nearest suitable facility
- Emergency replacement crew deployed within 24 hours
- Maintain medical insurance for all crew globally
- Telemedicine consultation available 24/7

Crew Strike/Labor Disputes:
- Immediate engagement with crew representatives
- Escalate to maritime labor union liaisons
- Engage alternative crew agency if unresolved within 48 hours
- Legal counsel involvement for contract disputes

CREW QUALIFICATION REQUIREMENTS:

Mandatory Certifications:
- STCW (Standards of Training, Certification and Watchkeeping)
- Valid passport with 12+ months validity
- Medical fitness certificate (renewed annually)
- Security awareness training (ISPS Code)
- Specialized training for cargo type (hazmat, refrigerated, etc.)

Verification Procedures:
- Document authentication before crew boarding
- Annual background checks for all crew
- Random drug and alcohol testing per company policy
- Performance evaluations by vessel captain

OPERATIONAL IMPACT MITIGATION:

When Crew Change Delays Occur:
- Notify customers of potential ETA impacts within 4 hours
- Assess if voyage can continue safely with current crew
- Determine if crew fatigue levels require port stop
- Calculate overtime costs and adjust voyage economics

Port Selection for Crew Changes:
- Primary hubs: Singapore, Dubai, Rotterdam, Houston
- 24/7 airport access and crew handling facilities
- Visa-free or visa-on-arrival for most nationalities
- Reliable crew boat and transportation services

COMPENSATION AND WELFARE:

Crew Welfare During Delays:
- Internet access for crew communication with families
- Extended shore leave opportunities where safe
- Mental health support and counseling services
- Recreational facilities and entertainment

Delay Compensation:
- Overtime pay at 1.5x standard rate for contract extensions
- Bonus payment for exceptional flexibility
- Priority crew rotation once replacement available
- Family support services during extended deployments

REGULATORY COMPLIANCE:

Maritime Labor Convention (MLC):
- Maximum working hours: 14 hours per day, 72 hours per week
- Minimum rest hours: 10 hours per day, 77 hours per week
- Document all working hour violations for safety review
- Immediate correction of chronic compliance issues

Flag State Requirements:
- Vessel must maintain minimum safe manning certificate
- Crew nationality restrictions per flag state rules
- Language proficiency requirements for bridge communication
- Regular inspections by flag state auditors

EMERGENCY CONTACTS:
Crew Management: crew@logistics.com
Visa Services: visa_team@maritimecrew.com
Medical Emergency: +1-555-0500 (24/7)
Labor Relations: labor@logistics.com
"""
}


# ===================================================================
# HELPER FUNCTIONS
# ===================================================================

def ensure_directory_exists(directory):
    """Create directory if it doesn't exist."""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"Created directory: {directory}")


def format_date(date_str):
    """Format datetime string to readable format."""
    try:
        dt = pd.to_datetime(date_str)
        return dt.strftime("%B %d, %Y at %I:%M %p")
    except:
        return "Date not available"


def generate_email_body(shipment_id, carrier, route, risk_factor, eta_original, eta_current):
    """Generate realistic email body content."""
    
    # Get delay explanation or use generic one
    explanation = DELAY_EXPLANATIONS.get(
        risk_factor, 
        f"The shipment has encountered {risk_factor}. Our team is actively working to resolve the situation."
    )
    
    # Calculate delay in hours
    try:
        eta_orig_dt = pd.to_datetime(eta_original)
        eta_curr_dt = pd.to_datetime(eta_current)
        delay_hours = int((eta_curr_dt - eta_orig_dt).total_seconds() / 3600)
        delay_str = f"{delay_hours} hours ({delay_hours // 24} days, {delay_hours % 24} hours)"
    except:
        delay_str = "Multiple days"
    
    email_body = f"""From: {random.choice(EMAIL_SENDERS)}
To: {random.choice(EMAIL_RECIPIENTS)}
Subject: URGENT: Delay Update for Shipment {shipment_id}
Date: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}
Priority: HIGH

Dear Logistics Team,

This is an urgent notification regarding shipment {shipment_id} currently operated by {carrier}.

SHIPMENT DETAILS:
-----------------
Shipment ID: {shipment_id}
Carrier: {carrier}
Route: {route}
Current Status: DELAYED

DELAY INFORMATION:
------------------
Reason: {risk_factor}
Delay Duration: {delay_str}

Original ETA: {format_date(eta_original)}
Revised ETA: {format_date(eta_current)}

SITUATION EXPLANATION:
----------------------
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
- Our operations team is in constant communication with {carrier}
- We will provide the next update within 24 hours or sooner if significant developments occur
- For urgent queries, please contact our emergency hotline: +1-555-LOGISTICS

We sincerely apologize for any inconvenience this delay may cause and appreciate your patience as we work to resolve this situation.

Best regards,

Operations Center
Global Logistics Network
24/7 Support: support@logistics.com
Emergency Hotline: +1-555-0100

---
This is an automated notification from our Shipment Tracking System.
Shipment Reference: {shipment_id}
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
    
    return email_body


# ===================================================================
# MAIN GENERATION FUNCTIONS
# ===================================================================

def generate_email_threads(shipments_df):
    """Generate email thread documents for shipments with risk factors."""
    
    print("\n" + "=" * 70)
    print("GENERATING EMAIL THREADS FOR AT-RISK SHIPMENTS")
    print("=" * 70)
    
    # STEP 1: Clear old email files to ensure fresh generation
    print("\n🗑️  Clearing old email files...")
    if os.path.exists(EMAIL_DIR):
        for filename in os.listdir(EMAIL_DIR):
            if filename.startswith("email_") and filename.endswith(".txt"):
                filepath = os.path.join(EMAIL_DIR, filename)
                os.remove(filepath)
                print(f"  🗑️  Removed: {filename}")
    
    # STEP 2: Filter shipments with Risk_Zone (includes Delayed AND Rerouted)
    # These are the shipments that actually have risk factors
    at_risk_shipments = shipments_df[shipments_df['Risk_Zone'].notna()].copy()
    
    print(f"\n📊 Found {len(at_risk_shipments)} shipments with risk zones")
    print(f"   Status breakdown:")
    for status in at_risk_shipments['Status'].unique():
        count = len(at_risk_shipments[at_risk_shipments['Status'] == status])
        print(f"   - {status}: {count}")
    
    email_count = 0
    
    for idx, ship in at_risk_shipments.iterrows():
        shipment_id = ship['ShipmentID']
        carrier = ship['Carrier']
        route = f"{ship['Source']} → {ship['Destination']}"
        
        # Get risk factor, handle NaN values
        risk_factor = ship['Risk_Factor_Log'] if pd.notna(ship['Risk_Factor_Log']) else "Unknown Delay"
        
        # Special handling for Rerouted shipments
        if ship['Status'] == 'Rerouted':
            risk_factor = ship['Risk_Factor_Log'] if pd.notna(ship['Risk_Factor_Log']) and ship['Risk_Factor_Log'] != 'None' else "Port Strike"
        
        eta_original = ship['ETA_Original']
        eta_current = ship['ETA_Current']
        
        # Generate email content
        email_content = generate_email_body(
            shipment_id, carrier, route, risk_factor, eta_original, eta_current
        )
        
        # Create filename
        risk_slug = risk_factor.lower().replace(" ", "_").replace("-", "_")
        filename = f"email_{shipment_id}_{risk_slug}.txt"
        filepath = os.path.join(EMAIL_DIR, filename)
        
        # Write email to file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(email_content)
        
        email_count += 1
        print(f"  ✅ Created: {filename} (Status: {ship['Status']}, Risk: {risk_factor})")
    
    print(f"\n📧 Total email threads generated: {email_count}")
    return email_count


def generate_sop_documents():
    """Generate Standard Operating Procedure documents."""
    
    print("\n" + "=" * 70)
    print("GENERATING SOP DOCUMENTS")
    print("=" * 70)
    
    sop_count = 0
    
    for filename, content in SOP_DOCUMENTS.items():
        filepath = os.path.join(SOP_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        sop_count += 1
        print(f"  ✅ Created: {filename}")
    
    print(f"\n📄 Total SOP documents generated: {sop_count}")
    return sop_count


def generate_summary_report(shipments_df, email_count, sop_count):
    """Generate summary report of document generation."""
    
    # Count at-risk shipments
    at_risk_count = len(shipments_df[shipments_df['Risk_Zone'].notna()])
    delayed_count = len(shipments_df[shipments_df['Status'] == 'Delayed'])
    rerouted_count = len(shipments_df[shipments_df['Status'] == 'Rerouted'])
    
    summary = f"""
{'=' * 70}
DOCUMENT GENERATION SUMMARY REPORT
{'=' * 70}

Generated: {datetime.now().strftime("%B %d, %Y at %I:%M %p")}

STATISTICS:
-----------
Total Shipments in Database: {len(shipments_df)}
At-Risk Shipments (with Risk Zones): {at_risk_count}
  ├─ Delayed: {delayed_count}
  └─ Rerouted: {rerouted_count}
Email Threads Generated: {email_count}
SOP Documents Generated: {sop_count}
Total Documents Created: {email_count + sop_count}

OUTPUT DIRECTORIES:
-------------------
Email Threads: {EMAIL_DIR}
SOP Documents: {SOP_DIR}

SHIPMENT STATUS BREAKDOWN:
--------------------------
"""
    
    for status in shipments_df['Status'].unique():
        count = len(shipments_df[shipments_df['Status'] == status])
        summary += f"{status}: {count} shipments\n"
    
    summary += f"""
RISK FACTOR DISTRIBUTION (At-Risk Shipments):
----------------------------------------------
"""
    
    # Get risk factors from all at-risk shipments
    at_risk_df = shipments_df[shipments_df['Risk_Zone'].notna()]
    if len(at_risk_df) > 0:
        risk_counts = at_risk_df['Risk_Factor_Log'].value_counts()
        for risk, count in risk_counts.items():
            summary += f"{risk}: {count} occurrences\n"
    else:
        summary += "No at-risk shipments found\n"
    
    summary += f"""
{'=' * 70}
✅ DOCUMENT GENERATION COMPLETE
{'=' * 70}

All documents are ready for RAG (Retrieval Augmented Generation) system ingestion.

The generated documents include:
1. Email threads with real ShipmentIDs from the database
2. Detailed delay explanations and ETAs
3. Comprehensive SOP documents for various scenarios
4. Realistic communication formats and professional language

Next Steps:
-----------
1. Verify document content in the output directories
2. Configure RAG system to ingest these text files
3. Test retrieval accuracy with sample queries
4. Monitor system performance and update documents as needed

For questions or issues, contact the development team.
"""
    
    return summary


# ===================================================================
# MAIN EXECUTION
# ===================================================================

def main():
    """Main execution function."""
    
    print("\n" + "=" * 70)
    print("RAG DOCUMENT GENERATOR - STARTING")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # Step 1: Load shipments data
    print("\n📂 Loading shipments data...")
    
    if not os.path.exists(SHIPMENTS_CSV):
        print(f"❌ ERROR: Shipments file not found: {SHIPMENTS_CSV}")
        print("Please run the data generator first: python src/utils/data_generator.py")
        return
    
    try:
        shipments_df = pd.read_csv(SHIPMENTS_CSV)
        print(f"✅ Loaded {len(shipments_df)} shipments from database")
    except Exception as e:
        print(f"❌ ERROR loading shipments: {str(e)}")
        return
    
    # Step 2: Create output directories
    print("\n📁 Creating output directories...")
    ensure_directory_exists(OUTPUT_DIR)
    ensure_directory_exists(EMAIL_DIR)
    ensure_directory_exists(SOP_DIR)
    
    # Step 3: Generate email threads
    email_count = generate_email_threads(shipments_df)
    
    # Step 4: Generate SOP documents
    sop_count = generate_sop_documents()
    
    # Step 5: Generate and display summary
    summary = generate_summary_report(shipments_df, email_count, sop_count)
    print(summary)
    
    # Step 6: Save summary to file
    summary_file = os.path.join(OUTPUT_DIR, "generation_summary.txt")
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(f"\n💾 Summary report saved to: {summary_file}")


if __name__ == "__main__":
    main()
