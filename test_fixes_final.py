"""
Test both fixes:
1. Invalid shipment message
2. Hurricane policy metadata
"""
from src.agents.graph import run_agent

print("="*70)
print("TEST 1: Invalid Shipment (Should show polite message)")
print("="*70)
result = run_agent("where is SHP-013?")
print(result)

print("\n" + "="*70)
print("TEST 2: Hurricane Policy (Should show correct metadata)")
print("="*70)
result = run_agent("what is policy on HURRICANE?")
print(result)

print("\n" + "="*70)
print("TESTING COMPLETE")
print("="*70)
