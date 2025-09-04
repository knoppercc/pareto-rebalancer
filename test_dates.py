#!/usr/bin/env python3
"""
Test script to demonstrate different date formats supported by the portfolio rebalancer.
This script shows how the same date (August 25, 2018) can be specified in various formats.

For allocation testing (automatic cash allocation, validation, etc.), run test_allocations.py
"""

import sys
from datetime import datetime
from rebalancer import PortfolioRebalancer

def test_date_formats():
    """Test various date formats and show they all resolve to the same timestamp"""

    rebalancer = PortfolioRebalancer()

    # Expected timestamp for August 25, 2018 00:00:00 UTC
    expected_timestamp = 1535148000  # This may vary based on timezone

    # Test cases with different date formats
    test_cases = [
        "@1535173200",      # Unix timestamp (with @ prefix)
        "2018-08-25",       # ISO format YYYY-MM-DD
        "25/08/2018",       # DD/MM/YYYY format
        "08/25/2018",       # MM/DD/YYYY format (US)
        "25/08/18",         # DD/MM/YY format (2-digit year)
        "08/25/18",         # MM/DD/YY format (2-digit year)
    ]

    print("Testing different date formats for August 25, 2018:")
    print("=" * 60)

    results = {}

    for date_str in test_cases:
        try:
            timestamp = rebalancer.parse_date(date_str)
            dt = datetime.fromtimestamp(timestamp)
            results[date_str] = timestamp
            print(f"{date_str:12} -> {timestamp:10} -> {dt.strftime('%Y-%m-%d %H:%M:%S')}")
        except ValueError as e:
            print(f"{date_str:12} -> ERROR: {e}")

    print("\nAll formats should resolve to the same date (August 25, 2018)")
    print("Note: Small differences in timestamps are due to timezone handling")

    # Check if all non-epoch timestamps resolve to the same date
    non_epoch_results = {k: v for k, v in results.items() if not k.startswith('@')}
    if non_epoch_results:
        dates = [datetime.fromtimestamp(ts).date() for ts in non_epoch_results.values()]
        if len(set(dates)) == 1:
            print("✓ All date formats correctly resolve to the same date")
        else:
            print("✗ Date formats resolve to different dates")

    print("\nError handling examples:")
    print("=" * 30)

    # Test error cases
    error_cases = [
        "15/15/2018",       # Invalid date (both day and month > 12)
        "@abc123",          # Invalid epoch timestamp
        "not-a-date",       # Unsupported format
        "32/01/2018",       # Invalid day
        "01/13/2018",       # Ambiguous in some locales, but should work
    ]

    for error_case in error_cases:
        try:
            timestamp = rebalancer.parse_date(error_case)
            dt = datetime.fromtimestamp(timestamp)
            print(f"{error_case:12} -> {timestamp:10} -> {dt.strftime('%Y-%m-%d %H:%M:%S')}")
        except ValueError as e:
            print(f"{error_case:12} -> ERROR: {e}")

def show_usage_examples():
    """Show practical usage examples"""
    print("\n" + "=" * 60)
    print("USAGE EXAMPLES")
    print("=" * 60)
    print("The following commands are all equivalent and start a $10,000 portfolio on August 25, 2018:")
    print()

    examples = [
        "python3 rebalancer.py 10000 @1535173200",
        "python3 rebalancer.py 10000 2018-08-25",
        "python3 rebalancer.py 10000 25/08/2018",
        "python3 rebalancer.py 10000 08/25/2018",
        "python3 rebalancer.py 10000 25/08/18",
        "python3 rebalancer.py 10000 08/25/18",
    ]

    for i, example in enumerate(examples, 1):
        print(f"{i}. {example}")

    print("\nNote: The script automatically detects your system locale to distinguish")
    print("between DD/MM and MM/DD formats when the date is ambiguous.")
    print("\nFor testing allocation functionality (automatic cash allocation,")
    print("validation, etc.), run: python3 test_allocations.py")

if __name__ == "__main__":
    print("Portfolio Rebalancer - Date Format Testing")
    print("This script demonstrates the flexible date parsing capabilities.")
    print("For allocation testing, see test_allocations.py\n")

    try:
        test_date_formats()
        show_usage_examples()
    except ImportError:
        print("Error: Could not import rebalancer module.")
        print("Make sure you're running this from the same directory as rebalancer.py")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
