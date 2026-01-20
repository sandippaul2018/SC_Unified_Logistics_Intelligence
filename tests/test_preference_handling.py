#!/usr/bin/env python3
"""
Test implicit preference handling (fastest/cheapest) in calculate_quote
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.agents.graph import run_agent

print("=" * 80)
print("TESTING IMPLICIT PREFERENCE HANDLING (FASTEST/CHEAPEST)")
print("=" * 80)

test_scenarios = [
    {
        "name": "Baseline - Explicit Mode",
        "query": "Quote Shanghai to LA Air 500kg",
        "expected_mode": "Air",
        "expected_in_response": "FINAL PRICE"
    },
    {
        "name": "Fastest Preference - Should Select Air",
        "query": "What's the fastest way to ship 500kg from Shanghai to LA?",
        "expected_mode": "Air",
        "expected_in_response": ["fastest", "Air"]
    },
    {
        "name": "Quickest Preference - Should Select Air",
        "query": "I need the quickest delivery for 1000kg from Mumbai to London",
        "expected_mode": "Air",
        "expected_in_response": ["quickest", "Air"]
    },
    {
        "name": "Cheapest Preference - Should Select Sea",
        "query": "What's the cheapest option for shipping 500kg from Shanghai to Rotterdam?",
        "expected_mode": "Sea",
        "expected_in_response": ["cheapest", "Sea"]
    },
    {
        "name": "Economical Preference - Should Select Sea",
        "query": "I want the most economical way to ship 2000kg from Mumbai to Singapore",
        "expected_mode": "Sea",
        "expected_in_response": ["economical", "Sea"]
    },
    {
        "name": "Budget Preference - Should Select Sea",
        "query": "Budget-friendly quote for 1500kg London to Hamburg",
        "expected_mode": "Sea",
        "expected_in_response": ["budget", "Sea"]
    },
    {
        "name": "Lowest Price - Should Select Sea",
        "query": "Get me the lowest price quote for 3000kg from Bangkok to Shanghai",
        "expected_mode": "Sea",
        "expected_in_response": ["lowest", "Sea"]
    },
]

print("\n")

for scenario_idx, scenario in enumerate(test_scenarios, 1):
    print("=" * 80)
    print("TEST %d: %s" % (scenario_idx, scenario['name']))
    print("Query: '%s'" % scenario['query'])
    print("Expected Mode: %s" % scenario['expected_mode'])
    print("-" * 80)
    
    try:
        response = run_agent(scenario['query'])
        
        # Check if quote was generated
        has_quote = "FINAL PRICE" in response
        
        if has_quote:
            print("[PASS] Quote generated successfully")
            
            # Check for expected strings in response
            expected_items = scenario['expected_in_response']
            if isinstance(expected_items, str):
                expected_items = [expected_items]
            
            found_all = True
            for item in expected_items:
                if item.lower() in response.lower():
                    print("       Found: '%s'" % item)
                else:
                    print("       MISSING: '%s'" % item)
                    found_all = False
            
            if found_all:
                print("       Status: PASS - All expected items found")
            else:
                print("       Status: PARTIAL - Some items missing")
        else:
            print("[FAIL] Quote not generated")
            print("Response: %s" % response[:150])
            
    except Exception as e:
        print("[ERROR] %s" % str(e))
    
    print()

print("=" * 80)
print("TESTING COMPLETE")
print("=" * 80)

print("""
EXPECTED RESULTS:
- Test 1-2: Explicit and fastest modes should work
- Test 3: "Fastest" should trigger Air mode with preference message
- Test 4: "Cheapest" should trigger Sea mode with preference message
- Test 5-7: Various synonyms should work correctly
""")
