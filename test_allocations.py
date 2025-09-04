#!/usr/bin/env python3
"""
Test script for portfolio allocation functionality.
Tests automatic cash allocation, validation, and error handling.
"""

import sys
import tempfile
import os
import yaml
from pathlib import Path
from rebalancer import PortfolioRebalancer

def create_test_config(allocations, config_path):
    """Create a temporary config file with specified allocations"""
    config = {'allocations': allocations}
    with open(config_path, 'w') as f:
        yaml.dump(config, f)

def test_auto_cash_allocation():
    """Test automatic cash allocation when crypto assets sum to < 100%"""
    print("Testing automatic cash allocation (< 100%)...")

    # Create temporary config with crypto assets totaling 69%
    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config_path = f.name

    try:
        # Test case: 69% crypto assets should result in 31% cash
        allocations = {
            'btc': '38.4',
            'eth': '20.1',
            'sol': '10.5'
        }
        create_test_config(allocations, config_path)

        rebalancer = PortfolioRebalancer(config_path=config_path)
        rebalancer.load_config()

        # Verify allocations
        expected = {
            'btc': 0.384,
            'eth': 0.201,
            'sol': 0.105,
            'cash': 0.31  # 100% - 69% = 31%
        }

        success = True
        for asset, expected_pct in expected.items():
            actual_pct = rebalancer.allocations.get(asset, 0)
            if abs(actual_pct - expected_pct) > 0.001:
                print(f"  ✗ {asset}: expected {expected_pct:.3f}, got {actual_pct:.3f}")
                success = False
            else:
                print(f"  ✓ {asset}: {actual_pct:.1%}")

        if success:
            print("  ✓ Automatic cash allocation working correctly")
        else:
            print("  ✗ Automatic cash allocation failed")

        return success

    finally:
        os.unlink(config_path)

def test_exact_100_percent():
    """Test allocation when crypto assets sum to exactly 100%"""
    print("\nTesting exact 100% allocation...")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config_path = f.name

    try:
        # Test case: exactly 100% crypto assets
        allocations = {
            'btc': '50.0',
            'eth': '30.0',
            'sol': '20.0'
        }
        create_test_config(allocations, config_path)

        rebalancer = PortfolioRebalancer(config_path=config_path)
        rebalancer.load_config()

        # Verify allocations
        expected = {
            'btc': 0.50,
            'eth': 0.30,
            'sol': 0.20,
            'cash': 0.00  # Should be 0% cash
        }

        success = True
        for asset, expected_pct in expected.items():
            actual_pct = rebalancer.allocations.get(asset, 0)
            if abs(actual_pct - expected_pct) > 0.001:
                print(f"  ✗ {asset}: expected {expected_pct:.3f}, got {actual_pct:.3f}")
                success = False
            else:
                print(f"  ✓ {asset}: {actual_pct:.1%}")

        if success:
            print("  ✓ Exact 100% allocation working correctly")
        else:
            print("  ✗ Exact 100% allocation failed")

        return success

    finally:
        os.unlink(config_path)

def test_over_100_percent_error():
    """Test error handling when crypto assets sum to > 100%"""
    print("\nTesting over 100% allocation error handling...")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config_path = f.name

    try:
        # Test case: 110% crypto assets should cause error
        allocations = {
            'btc': '50.0',
            'eth': '40.0',
            'sol': '20.0'  # Total = 110%
        }
        create_test_config(allocations, config_path)

        rebalancer = PortfolioRebalancer(config_path=config_path)

        # This should raise SystemExit due to sys.exit(1) in load_config
        try:
            rebalancer.load_config()
            print("  ✗ Expected error for >100% allocation, but none occurred")
            return False
        except SystemExit as e:
            if e.code == 1:
                print("  ✓ Correctly exits with error for >100% allocation")
                return True
            else:
                print(f"  ✗ Unexpected exit code: {e.code}")
                return False

    finally:
        os.unlink(config_path)

def test_edge_cases():
    """Test edge cases and boundary conditions"""
    print("\nTesting edge cases...")

    test_cases = [
        # Very small percentages
        ({'btc': '0.1', 'eth': '0.05', 'sol': '0.01'}, 'small percentages'),
        # Large percentage with small remainder
        ({'btc': '99.9', 'eth': '0.05', 'sol': '0.04'}, 'large percentage'),
        # Decimal precision
        ({'btc': '33.333', 'eth': '33.333', 'sol': '33.333'}, 'decimal precision'),
    ]

    success_count = 0

    for allocations, description in test_cases:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            config_path = f.name

        try:
            create_test_config(allocations, config_path)
            rebalancer = PortfolioRebalancer(config_path=config_path)
            rebalancer.load_config()

            # Calculate expected cash allocation
            crypto_total = sum(float(pct) for pct in allocations.values())
            expected_cash = (100.0 - crypto_total) / 100.0
            actual_cash = rebalancer.allocations.get('cash', 0)

            # Verify total allocations sum to 1.0
            total_allocation = sum(rebalancer.allocations.values())

            if abs(total_allocation - 1.0) < 0.001 and abs(actual_cash - expected_cash) < 0.001:
                print(f"  ✓ {description}: cash={actual_cash:.1%}, total={total_allocation:.1%}")
                success_count += 1
            else:
                print(f"  ✗ {description}: cash={actual_cash:.1%} (expected {expected_cash:.1%}), total={total_allocation:.1%}")

        finally:
            os.unlink(config_path)

    print(f"  Edge cases passed: {success_count}/{len(test_cases)}")
    return success_count == len(test_cases)

def test_backward_compatibility():
    """Test that explicit cash allocation still works (backward compatibility)"""
    print("\nTesting backward compatibility with explicit cash...")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config_path = f.name

    try:
        # Test case: explicit cash allocation (old style)
        allocations = {
            'btc': '38.4',
            'eth': '20.1',
            'sol': '10.5',
            'cash': '31.0'  # Explicitly set cash
        }
        create_test_config(allocations, config_path)

        rebalancer = PortfolioRebalancer(config_path=config_path)
        rebalancer.load_config()

        # Verify that explicit cash allocation is preserved
        expected = {
            'btc': 0.384,
            'eth': 0.201,
            'sol': 0.105,
            'cash': 0.31
        }

        success = True
        for asset, expected_pct in expected.items():
            actual_pct = rebalancer.allocations.get(asset, 0)
            if abs(actual_pct - expected_pct) > 0.001:
                print(f"  ✗ {asset}: expected {expected_pct:.3f}, got {actual_pct:.3f}")
                success = False
            else:
                print(f"  ✓ {asset}: {actual_pct:.1%}")

        if success:
            print("  ✓ Backward compatibility maintained")
        else:
            print("  ✗ Backward compatibility broken")

        return success

    finally:
        os.unlink(config_path)

def test_with_explicit_cash_over_100():
    """Test error handling when explicit allocations (including cash) exceed 100%"""
    print("\nTesting explicit allocations over 100%...")

    with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
        config_path = f.name

    try:
        # Test case: explicit allocations totaling 110%
        allocations = {
            'btc': '40.0',
            'eth': '30.0',
            'sol': '20.0',
            'cash': '20.0'  # Total = 110%
        }
        create_test_config(allocations, config_path)

        rebalancer = PortfolioRebalancer(config_path=config_path)

        try:
            rebalancer.load_config()
            print("  ✗ Expected error for explicit >100% allocation, but none occurred")
            return False
        except SystemExit as e:
            if e.code == 1:
                print("  ✓ Correctly exits with error for explicit >100% allocation")
                return True
            else:
                print(f"  ✗ Unexpected exit code: {e.code}")
                return False

    finally:
        os.unlink(config_path)

def run_all_tests():
    """Run all allocation tests"""
    print("Portfolio Rebalancer - Allocation Testing")
    print("=" * 50)

    tests = [
        test_auto_cash_allocation,
        test_exact_100_percent,
        test_over_100_percent_error,
        test_edge_cases,
        test_backward_compatibility,
        test_with_explicit_cash_over_100,
    ]

    passed = 0
    total = len(tests)

    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"  ✗ Test {test_func.__name__} failed with exception: {e}")

    print("\n" + "=" * 50)
    print(f"RESULTS: {passed}/{total} tests passed")

    if passed == total:
        print("✓ All allocation tests passed!")
        return True
    else:
        print(f"✗ {total - passed} test(s) failed")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except ImportError:
        print("Error: Could not import rebalancer module.")
        print("Make sure you're running this from the same directory as rebalancer.py")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
