#!/usr/bin/env python3
"""
Test weight extraction with kg and tons/tonnes conversion in calculate_quote
"""
import sys
import os
import re
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

print("=" * 70)
print("TESTING WEIGHT EXTRACTION - KG AND TONS CONVERSION")
print("=" * 70)

# Test the regex patterns directly
test_cases = [
    ("Quote Shanghai to LA Air 500kg", 500, "kg"),
    ("Quote Shanghai to LA Air 2.5 tons", 2500, "tons->kg"),
    ("Air freight quote 3 tonnes from Shanghai to LA", 3000, "tonnes->kg"),
    ("Express price for 1.5 tons Road shipment Bangkok to Singapore", 1500, "tons->kg"),
    ("Sea shipment 10 tonnes from Mumbai to London", 10000, "tonnes->kg"),
    ("How much for 500kg from Shanghai to LA by Air", 500, "kg"),
]

print("\nTesting regex patterns:\n")

for i, (query, expected_kg, description) in enumerate(test_cases, 1):
    query_lower = query.lower()
    
    # First try kg pattern
    weight_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|kilograms?|kgs?)', query_lower)
    
    # If not found, try tons/tonnes pattern
    weight = None
    if weight_match:
        weight = float(weight_match.group(1))
        conversion = "kg (direct)"
    else:
        weight_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:ton(?:ne)?s?)', query_lower)
        if weight_match:
            weight = float(weight_match.group(1)) * 1000
            conversion = f"tons ({weight_match.group(1)} tons × 1000)"
        else:
            weight = None
            conversion = "FAILED"
    
    print(f"Test {i}: {description}")
    print(f"  Query: '{query}'")
    print(f"  Expected: {expected_kg}kg")
    print(f"  Extracted: {weight}kg ({conversion})")
    
    if weight == expected_kg:
        print(f"  ✅ PASS")
    else:
        print(f"  ❌ FAIL - Expected {expected_kg}kg but got {weight}kg")
    
    print()

print("=" * 70)
print("REGEX VALIDATION COMPLETE")
print("=" * 70)
print("\nNow testing the actual tool invocation through the agent graph:\n")

# Now test through the agent system
from src.agents.graph import run_agent
from langchain_core.messages import HumanMessage

test_queries = [
    "Quote Shanghai to LA Air 2.5 tons",
    "Air freight 3 tonnes from Shanghai to LA",
    "Sea shipment 10 tonnes Mumbai to London",
]

for i, query in enumerate(test_queries, 1):
    print(f"\nAgent Test {i}: '{query}'")
    print("-" * 50)
    
    try:
        result = run_agent(query)
        
        # Check response
        if "FINAL PRICE" in result:
            print("✅ Quote generated successfully")
            # Extract price line
            lines = result.split('\n')
            for line in lines:
                if "FINAL PRICE" in line or "PRICE:" in line:
                    print(f"   {line.strip()}")
        elif "Invalid Query" in result or "couldn't find" in result.lower():
            print("❌ Failed to extract weight")
            print(f"   {result[:150]}")
        else:
            print("⚠️ Response received")
            print(f"   {result[:200]}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

print("\n" + "=" * 70)
print("AGENT TEST COMPLETE")
print("=" * 70)
