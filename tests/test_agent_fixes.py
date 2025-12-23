"""
Quick test of agent fixes
"""
from src.agents.graph import run_agent

print("="*70)
print("TEST 1: Shipment Query (Should show bullet points)")
print("="*70)
result = run_agent("Where is SHP-0034?")
print(result)

print("\n" + "="*70)
print("TEST 2: Hurricane Policy (Should show relevant section only)")
print("="*70)
result = run_agent("What is the hurricane response procedure?")
print(result)

print("\n" + "="*70)
print("TESTING COMPLETE")
print("="*70)
