"""
Test Level 1 specific extraction
"""
from src.agents.tools import consult_policy_documents

print("="*70)
print("TEST: Level 1 CUSTOMS HOLD RESPONSE (Should show ONLY Level 1)")
print("="*70)

result = consult_policy_documents.invoke({
    "query": "what is Level 1 CUSTOMS HOLD RESPONSE policy we have?"
})

print(result)
print("\n" + "="*70)
print("TESTING COMPLETE - Check if ONLY Level 1 is shown")
print("="*70)
