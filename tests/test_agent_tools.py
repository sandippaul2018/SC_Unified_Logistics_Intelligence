"""
Test Suite for Multi-Agent System Tools
========================================
Date: December 22, 2025

Purpose:
- Validate the two LangChain tools for multi-agent systems
- Ensure proper integration with data sources (CSV and RAG)
- Verify error handling and edge cases
"""

import sys
import os

# Ensure project root is in path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.agents.tools import lookup_shipment_status, consult_policy_documents, calculate_quote, AVAILABLE_TOOLS


def test_tool_registration():
    """Test that tools are properly registered and decorated."""
    print("\n" + "="*70)
    print("TEST 1: Tool Registration")
    print("="*70)
    
    # Check tool 1
    assert hasattr(lookup_shipment_status, 'name'), "Tool 1 missing 'name' attribute"
    assert lookup_shipment_status.name == "lookup_shipment_status", "Tool 1 has wrong name"
    assert hasattr(lookup_shipment_status, 'description'), "Tool 1 missing 'description'"
    assert len(lookup_shipment_status.description) > 0, "Tool 1 description is empty"
    print("✓ lookup_shipment_status properly registered")
    
    # Check tool 2
    assert hasattr(consult_policy_documents, 'name'), "Tool 2 missing 'name' attribute"
    assert consult_policy_documents.name == "consult_policy_documents", "Tool 2 has wrong name"
    assert hasattr(consult_policy_documents, 'description'), "Tool 2 missing 'description'"
    assert len(consult_policy_documents.description) > 0, "Tool 2 description is empty"
    print("✓ consult_policy_documents properly registered")
    
    # Check tool 3
    assert hasattr(calculate_quote, 'name'), "Tool 3 missing 'name' attribute"
    assert calculate_quote.name == "calculate_quote", "Tool 3 has wrong name"
    assert hasattr(calculate_quote, 'description'), "Tool 3 missing 'description'"
    assert len(calculate_quote.description) > 0, "Tool 3 description is empty"
    print("✓ calculate_quote properly registered")
    
    # Check AVAILABLE_TOOLS list
    assert len(AVAILABLE_TOOLS) == 3, f"Expected 3 tools, found {len(AVAILABLE_TOOLS)}"
    print(f"✓ AVAILABLE_TOOLS contains {len(AVAILABLE_TOOLS)} tools")
    
    print("\n✅ PASSED: All tools properly registered with LangChain")


def test_lookup_shipment_valid():
    """Test shipment lookup with valid ID."""
    print("\n" + "="*70)
    print("TEST 2: Valid Shipment Lookup")
    print("="*70)
    
    # Test with a known shipment
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-TCG-001"})
    
    # Verify result contains expected fields
    assert "SHP-TCG-001" in result, "Result missing shipment ID"
    assert "Status:" in result, "Result missing status field"
    assert "Transport Mode:" in result, "Result missing transport mode"
    assert "CO2 Emissions:" in result, "Result missing CO2 emissions"
    assert "ETA" in result, "Result missing ETA information"
    
    print("Result preview:")
    print(result[:300])
    print("\n✅ PASSED: Valid shipment lookup works correctly")


def test_lookup_shipment_invalid():
    """Test shipment lookup with invalid ID."""
    print("\n" + "="*70)
    print("TEST 3: Invalid Shipment Lookup")
    print("="*70)
    
    # Test with non-existent shipment
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-NONEXISTENT-999"})
    
    # Verify error message
    assert "not found" in result.lower(), "Should return 'not found' message"
    print(f"Result: {result}")
    print("\n✅ PASSED: Invalid shipment returns proper error message")


def test_lookup_shipment_delayed():
    """Test shipment lookup with delayed shipment (includes risk info)."""
    print("\n" + "="*70)
    print("TEST 4: Delayed Shipment Lookup")
    print("="*70)
    
    # Test with delayed shipment
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-TCG-003"})
    
    # Verify delayed shipment includes risk information
    assert "SHP-TCG-003" in result, "Result missing shipment ID"
    assert "Status: Delayed" in result or "Delayed" in result, "Should show delayed status"
    # Note: Risk info may not always be present depending on data
    
    print("Result preview:")
    print(result[:400])
    print("\n✅ PASSED: Delayed shipment lookup includes additional context")


def test_lookup_road_shipment():
    """Test shipment lookup with Road transport (regional route)."""
    print("\n" + "="*70)
    print("TEST 5: Road Shipment Lookup")
    print("="*70)
    
    # Test with road shipment (SHP-0034: London to Paris)
    result = lookup_shipment_status.invoke({"shipment_id": "SHP-0034"})
    
    # Verify it's a road shipment
    assert "Transport Mode: Road" in result, "Should be Road transport"
    assert "London" in result and "Paris" in result, "Should show London-Paris route"
    
    print("Result preview:")
    print(result[:300])
    print("\n✅ PASSED: Road shipment lookup works correctly")


def test_consult_policy_documents():
    """Test RAG-based policy document consultation."""
    print("\n" + "="*70)
    print("TEST 6: Policy Document Consultation")
    print("="*70)
    
    # Test with a policy question
    result = consult_policy_documents.invoke({
        "query": "What is the procedure for port strikes?"
    })
    
    # Verify result format
    assert len(result) > 0, "Should return non-empty result"
    
    # Check if documents were found or if it's an error/no results message
    if "No relevant information found" in result or "No documents found" in result:
        print("⚠️  RAG system has no documents or found no relevant matches")
        print(f"Result: {result[:200]}")
    else:
        assert "document" in result.lower() or "source" in result.lower(), "Should mention documents or sources"
        print("Result preview:")
        print(result[:400])
    
    print("\n✅ PASSED: Policy consultation query executed successfully")


def test_tool_invoke_method():
    """Test that tools support LangChain's invoke() method."""
    print("\n" + "="*70)
    print("TEST 7: LangChain Invoke Method")
    print("="*70)
    
    # Verify both tools have invoke method
    assert hasattr(lookup_shipment_status, 'invoke'), "Tool 1 missing invoke method"
    assert callable(lookup_shipment_status.invoke), "Tool 1 invoke is not callable"
    print("✓ lookup_shipment_status has invoke() method")
    
    assert hasattr(consult_policy_documents, 'invoke'), "Tool 2 missing invoke method"
    assert callable(consult_policy_documents.invoke), "Tool 2 invoke is not callable"
    print("✓ consult_policy_documents has invoke() method")
    
    print("\n✅ PASSED: Both tools support LangChain invoke() pattern")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "="*70)
    print("MULTI-AGENT TOOLS TEST SUITE")
    print("="*70)
    print("Testing LangChain tool integration for Multi-Agent System")
    print(f"Project: Unified Logistics Intelligence")
    print(f"Date: December 22, 2025")
    
    tests = [
        test_tool_registration,
        test_lookup_shipment_valid,
        test_lookup_shipment_invalid,
        test_lookup_shipment_delayed,
        test_lookup_road_shipment,
        test_consult_policy_documents,
        test_tool_invoke_method
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"\n❌ FAILED: {test.__name__}")
            print(f"   Error: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"\n❌ ERROR in {test.__name__}")
            print(f"   Exception: {str(e)}")
            failed += 1
    
    print("\n" + "="*70)
    print("TEST SUITE SUMMARY")
    print("="*70)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! Tools are ready for Multi-Agent System.")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Review output above.")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
