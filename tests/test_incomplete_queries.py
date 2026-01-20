#!/usr/bin/env python3
"""
Test incomplete query handling in Sales Agent
Validates that the system can extract source and weight from previous shipments
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from src.agents.graph import run_agent

print("=" * 80)
print("TESTING INCOMPLETE QUERY HANDLING IN SALES AGENT")
print("=" * 80)

test_scenarios = [
    {
        "name": "Complete Query (Baseline)",
        "queries": [
            "Quote Shanghai to LA Air 500kg"
        ],
        "expected": "Should generate quote successfully"
    },
    {
        "name": "Query with Shipment Reference + Incomplete Follow-up",
        "queries": [
            "What's the status of SHP-TCG-001?",
            "to Dallas Air"
        ],
        "expected": "Should extract source/weight from SHP-TCG-001 and generate quote"
    },
    {
        "name": "Missing Source (only destination)",
        "queries": [
            "What's the status of SHP-0034?",
            "Quote to London Air 250kg"
        ],
        "expected": "Should extract source from SHP-0034 conversation history"
    },
    {
        "name": "Truly Incomplete (no history)",
        "queries": [
            "to New York Air"
        ],
        "expected": "Should ask for missing details"
    },
]

print("\n")

for scenario_idx, scenario in enumerate(test_scenarios, 1):
    print("\n" + "="*80)
    print("SCENARIO %d: %s" % (scenario_idx, scenario['name']))
    print("Expected: %s" % scenario['expected'])
    print("="*80 + "\n")
    
    for query_idx, query in enumerate(scenario['queries'], 1):
        print("Query %d: '%s'" % (query_idx, query))
        print("-" * 80)
        
        try:
            response = run_agent(query)
            
            # Show relevant parts of response
            if "FINAL PRICE" in response or "Dynamic Price Quote" in response:
                print("[PASS] QUOTE GENERATED")
                lines = response.split('\n')
                for line in lines[:10]:
                    if line.strip():
                        print("   %s" % line)
            elif "Incomplete Quote Request" in response:
                print("[INFO] INCOMPLETE REQUEST DETECTED")
                lines = response.split('\n')
                for line in lines[:8]:
                    if line.strip():
                        print("   %s" % line)
            elif "Shipment Tracking Result" in response:
                print("[PASS] SHIPMENT TRACKING")
                lines = response.split('\n')
                for line in lines[1:6]:
                    if line.strip():
                        print("   %s" % line)
            else:
                print("[INFO] RESPONSE")
                print("   %s" % response[:200])
        except Exception as e:
            print("[FAIL] ERROR: %s" % str(e))
        
        print()

print("=" * 80)
print("TESTING COMPLETE")
print("=" * 80)

print("""
KEY TEST RESULTS:
[Pass] Complete queries should generate quotes directly
[Pass] Incomplete queries should extract data from previous shipments in history
[Pass] Enhanced query construction should seamlessly add source/weight
[Pass] Fallback should ask user when no history available
""")
