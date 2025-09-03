#!/usr/bin/env python3
"""
Standalone Data Updater for Portfolio Rebalancer

This script downloads the latest cryptocurrency price data from external sources
and saves them as CSV files in the data/ directory. It can be run independently
or called by the main rebalancer script.
"""

import requests
import sys
import time
from pathlib import Path
import argparse
import pandas as pd


class DataUpdater:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_urls = {
            'btc': 'https://img.bgstatic.com/multiLang/coinHistory/bitcoin.xlsx',
            'eth': 'https://img.bgstatic.com/multiLang/coinHistory/ethereum.xlsx',
            'sol': 'https://img.bgstatic.com/multiLang/coinHistory/solana.xlsx'
        }
        self.file_mapping = {
            'btc': 'bitcoin.xlsx - 0.csv',
            'eth': 'ethereum.xlsx - 0.csv',
            'sol': 'solana.xlsx - 0.csv'
        }

    def is_file_outdated(self, filepath, max_age_hours=24):
        """Check if a file is older than max_age_hours"""
        if not filepath.exists():
            return True

        file_age = time.time() - filepath.stat().st_mtime
        max_age_seconds = max_age_hours * 3600
        return file_age > max_age_seconds

    def get_file_age(self, filepath):
        """Get the age of a file in hours"""
        if not filepath.exists():
            return None

        file_age_seconds = time.time() - filepath.stat().st_mtime
        return file_age_seconds / 3600

    def download_data_file(self, asset, url, force=False):
        """Download Excel file and convert to CSV for the given asset"""
        filename = self.file_mapping.get(asset)
        if not filename:
            raise ValueError(f"Unknown asset: {asset}")

        filepath = self.data_dir / filename

        if not force and not self.is_file_outdated(filepath):
            age_hours = self.get_file_age(filepath)
            print(f"{asset.upper()} data file is up to date (age: {age_hours:.1f} hours)")
            return True

        print(f"Downloading {asset.upper()} data from {url}...")

        try:
            # Create data directory if it doesn't exist
            self.data_dir.mkdir(exist_ok=True)

            # Download the Excel file
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Validate that we got some data
            if len(response.content) < 100:  # Sanity check
                raise ValueError(f"Downloaded file appears to be too small ({len(response.content)} bytes)")

            # Create a temporary Excel file path
            temp_excel_path = self.data_dir / f"temp_{asset}.xlsx"

            # Save the Excel file temporarily
            with open(temp_excel_path, 'wb') as f:
                f.write(response.content)

            # Convert Excel to CSV using pandas
            print(f"Converting {asset.upper()} Excel file to CSV...")
            df = pd.read_excel(temp_excel_path, engine='openpyxl')
            df.to_csv(filepath, index=False)

            # Clean up temporary Excel file
            temp_excel_path.unlink()

            # Verify the CSV file was written correctly
            if not filepath.exists() or filepath.stat().st_size == 0:
                raise ValueError("Failed to write CSV file or file is empty")

            print(f"✓ Successfully downloaded and converted {asset.upper()} data to {filepath} ({filepath.stat().st_size:,} bytes)")
            return True

        except requests.RequestException as e:
            print(f"✗ Error downloading {asset.upper()} data: {e}")
            return False
        except pd.errors.EmptyDataError as e:
            print(f"✗ Error: Downloaded {asset.upper()} file appears to be empty or invalid")
            return False
        except Exception as e:
            print(f"✗ Unexpected error downloading {asset.upper()} data: {e}")
            return False

    def update_all_files(self, force=False, max_age_hours=24):
        """Update all data files if they are outdated"""
        print("Checking cryptocurrency data files...")
        print("=" * 50)

        updated_count = 0
        failed_count = 0

        for asset, filename in self.file_mapping.items():
            filepath = self.data_dir / filename
            url = self.data_urls[asset]

            try:
                if self.download_data_file(asset, url, force):
                    if force or self.is_file_outdated(filepath, max_age_hours):
                        updated_count += 1
                else:
                    failed_count += 1
                    if not filepath.exists():
                        print(f"✗ Critical: {asset.upper()} data file is missing and could not be downloaded")
                        return False
            except Exception as e:
                print(f"✗ Failed to process {asset.upper()}: {e}")
                failed_count += 1

        print("=" * 50)
        if updated_count > 0:
            print(f"✓ Updated {updated_count} data file(s)")
        if failed_count > 0:
            print(f"✗ Failed to update {failed_count} data file(s)")

        if failed_count == 0:
            print("✓ All data files are up to date and available")

        return failed_count == 0

    def show_status(self):
        """Show the current status of all data files"""
        print("Data Files Status")
        print("=" * 40)

        for asset, filename in self.file_mapping.items():
            filepath = self.data_dir / filename

            if filepath.exists():
                age_hours = self.get_file_age(filepath)
                size_bytes = filepath.stat().st_size

                status = "✓ Current" if age_hours < 24 else "⚠ Outdated"
                print(f"{asset.upper():3}: {status} (age: {age_hours:.1f}h, size: {size_bytes:,} bytes)")
            else:
                print(f"{asset.upper():3}: ✗ Missing")

        print("=" * 40)


def main():
    parser = argparse.ArgumentParser(
        description="Update cryptocurrency price data files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 update_data.py                    # Update outdated files (>24h old)
  python3 update_data.py --force            # Force update all files
  python3 update_data.py --status           # Show current file status
  python3 update_data.py --max-age 12       # Update files older than 12 hours
        """)

    parser.add_argument('--force', '-f', action='store_true',
                       help='Force update all files regardless of age')
    parser.add_argument('--status', '-s', action='store_true',
                       help='Show status of data files without updating')
    parser.add_argument('--max-age', '-m', type=int, default=24,
                       help='Maximum file age in hours before update (default: 24)')
    parser.add_argument('--data-dir', '-d', default='data',
                       help='Data directory path (default: data)')

    args = parser.parse_args()

    updater = DataUpdater(args.data_dir)

    if args.status:
        updater.show_status()
        return

    try:
        success = updater.update_all_files(force=args.force, max_age_hours=args.max_age)
        if not success:
            print("\nSome files could not be updated. Check your internet connection.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\nUpdate cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
