"""
Direct test of individual tools
"""
from src.agents.tools import lookup_shipment_status, consult_policy_documents

print("="*70)
print("TEST 1: Shipment Lookup (Direct)")
print("="*70)
result = lookup_shipment_status.invoke({"shipment_id": "SHP-0034"})
print(result)

print("\n" + "="*70)
print("TEST 2: Policy Consultation (Direct)")
print("="*70)
print("Querying: 'What is the hurricane response procedure?'")
result = consult_policy_documents.invoke({"query": "What is the hurricane response procedure?"})
print(result)

print("\n" + "="*70)
print("TESTING COMPLETE")
print("="*70)
