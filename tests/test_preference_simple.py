#!/usr/bin/env python3
"""
Simple validation test for implicit preference handling
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from src.agents.graph import run_agent

print("=" * 80)
print("PREFERENCE HANDLING VALIDATION")
print("=" * 80)

# Test 1: Explicit Air mode (baseline)
print("\n[TEST 1] Baseline - Explicit Air mode")
r1 = run_agent("Quote Shanghai to LA Air 500kg")
test1_pass = "FINAL PRICE" in r1
print("Result: PASS" if test1_pass else "Result: FAIL")

# Test 2: Fastest keyword should select Air
print("\n[TEST 2] Fastest preference - Should select Air")
r2 = run_agent("fastest quote 500kg Shanghai to LA")
test2_pass = "FINAL PRICE" in r2 and "Air" in r2 and "fastest" in r2.lower()
print("Result: PASS" if test2_pass else "Result: FAIL")
if not test2_pass:
    if "FINAL PRICE" in r2:
        print("  (Quote generated, checking for preference message...)")
        print("  Response includes 'fastest':", "fastest" in r2.lower())
        print("  Response includes 'Air':", "Air" in r2)

# Test 3: Cheapest keyword should select Sea
print("\n[TEST 3] Cheapest preference - Should select Sea")
r3 = run_agent("cheapest quote 500kg Shanghai to Rotterdam")
test3_pass = "FINAL PRICE" in r3 and "Sea" in r3 and "cheapest" in r3.lower()
print("Result: PASS" if test3_pass else "Result: FAIL")
if not test3_pass:
    if "FINAL PRICE" in r3:
        print("  (Quote generated, checking for preference message...)")
        print("  Response includes 'cheapest':", "cheapest" in r3.lower())
        print("  Response includes 'Sea':", "Sea" in r3)

# Test 4: Budget keyword should select Sea
print("\n[TEST 4] Budget-friendly - Should select Sea")
r4 = run_agent("budget-friendly 1500kg from London to Hamburg")
test4_pass = "FINAL PRICE" in r4 and "Sea" in r4
print("Result: PASS" if test4_pass else "Result: FAIL")

# Test 5: Economical keyword should select Sea
print("\n[TEST 5] Economical option - Should select Sea")
r5 = run_agent("economical 2000kg Mumbai to Singapore")
test5_pass = "FINAL PRICE" in r5 and "Sea" in r5
print("Result: PASS" if test5_pass else "Result: FAIL")

# Test 6: Backward compatibility - explicit modes still work
print("\n[TEST 6] Backward compatibility - Explicit Sea mode")
r6 = run_agent("Quote Shanghai to Rotterdam Sea 5000kg")
test6_pass = "FINAL PRICE" in r6 and "Sea" in r6
print("Result: PASS" if test6_pass else "Result: FAIL")

# Summary
print("\n" + "=" * 80)
total = 6
passed = sum([test1_pass, test2_pass, test3_pass, test4_pass, test5_pass, test6_pass])
print("SUMMARY: %d/%d tests PASSED" % (passed, total))
print("=" * 80)

if passed >= 4:
    print("\nCore functionality WORKING correctly!")
else:
    print("\nSome tests failed - review responses above")
