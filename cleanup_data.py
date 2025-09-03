#!/usr/bin/env python3
"""
Data Cleanup Utility for Portfolio Rebalancer

This script helps manage and clean up data files for the portfolio rebalancer.
It can remove old files, clear temporary files, and reset the data directory.
"""

import argparse
import os
import time
from pathlib import Path
import sys


class DataCleaner:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.file_mapping = {
            'btc': 'bitcoin.xlsx - 0.csv',
            'eth': 'ethereum.xlsx - 0.csv',
            'sol': 'solana.xlsx - 0.csv'
        }

    def get_file_info(self, filepath):
        """Get file information including age and size"""
        if not filepath.exists():
            return None

        stat = filepath.stat()
        age_hours = (time.time() - stat.st_mtime) / 3600
        size_bytes = stat.st_size

        return {
            'age_hours': age_hours,
            'size_bytes': size_bytes,
            'modified_time': stat.st_mtime
        }

    def list_files(self):
        """List all files in the data directory with their information"""
        print("Data Directory Contents:")
        print("=" * 50)

        if not self.data_dir.exists():
            print("Data directory does not exist.")
            return

        files_found = False

        # List expected CSV files
        for asset, filename in self.file_mapping.items():
            filepath = self.data_dir / filename
            info = self.get_file_info(filepath)

            if info:
                status = "✓ Current" if info['age_hours'] < 24 else "⚠ Old"
                print(f"{asset.upper():3}: {status} | {info['age_hours']:.1f}h old | {info['size_bytes']:,} bytes")
                files_found = True
            else:
                print(f"{asset.upper():3}: ✗ Missing")

        # List any other files in the directory
        if self.data_dir.exists():
            other_files = []
            for item in self.data_dir.iterdir():
                if item.is_file() and item.name not in self.file_mapping.values():
                    other_files.append(item)

            if other_files:
                print("\nOther files:")
                for filepath in other_files:
                    info = self.get_file_info(filepath)
                    if info:
                        print(f"  {filepath.name} | {info['age_hours']:.1f}h old | {info['size_bytes']:,} bytes")
                    files_found = True

        if not files_found:
            print("No files found in data directory.")

        print("=" * 50)

    def remove_old_files(self, max_age_hours=24):
        """Remove files older than specified age"""
        if not self.data_dir.exists():
            print("Data directory does not exist.")
            return

        removed_count = 0
        print(f"Removing files older than {max_age_hours} hours...")

        for item in self.data_dir.iterdir():
            if item.is_file():
                info = self.get_file_info(item)
                if info and info['age_hours'] > max_age_hours:
                    try:
                        item.unlink()
                        print(f"✓ Removed {item.name} (age: {info['age_hours']:.1f}h)")
                        removed_count += 1
                    except Exception as e:
                        print(f"✗ Failed to remove {item.name}: {e}")

        if removed_count == 0:
            print("No old files to remove.")
        else:
            print(f"Removed {removed_count} old file(s).")

    def remove_temp_files(self):
        """Remove temporary files (e.g., temp_*.xlsx)"""
        if not self.data_dir.exists():
            print("Data directory does not exist.")
            return

        removed_count = 0
        print("Removing temporary files...")

        for item in self.data_dir.iterdir():
            if item.is_file() and (item.name.startswith('temp_') or item.name.endswith('.xlsx')):
                try:
                    item.unlink()
                    print(f"✓ Removed temporary file {item.name}")
                    removed_count += 1
                except Exception as e:
                    print(f"✗ Failed to remove {item.name}: {e}")

        if removed_count == 0:
            print("No temporary files found.")
        else:
            print(f"Removed {removed_count} temporary file(s).")

    def clear_all_data(self):
        """Remove all files in the data directory"""
        if not self.data_dir.exists():
            print("Data directory does not exist.")
            return

        files = list(self.data_dir.iterdir())
        if not files:
            print("Data directory is already empty.")
            return

        print(f"WARNING: This will remove all {len(files)} files in the data directory!")
        confirmation = input("Are you sure? Type 'yes' to confirm: ")

        if confirmation.lower() != 'yes':
            print("Operation cancelled.")
            return

        removed_count = 0
        for item in files:
            if item.is_file():
                try:
                    item.unlink()
                    print(f"✓ Removed {item.name}")
                    removed_count += 1
                except Exception as e:
                    print(f"✗ Failed to remove {item.name}: {e}")

        print(f"Removed {removed_count} file(s).")

    def get_total_size(self):
        """Calculate total size of all files in data directory"""
        if not self.data_dir.exists():
            return 0

        total_size = 0
        file_count = 0

        for item in self.data_dir.iterdir():
            if item.is_file():
                total_size += item.stat().st_size
                file_count += 1

        return total_size, file_count

    def show_summary(self):
        """Show summary statistics of the data directory"""
        print("Data Directory Summary:")
        print("=" * 30)

        if not self.data_dir.exists():
            print("Data directory does not exist.")
            return

        total_size, file_count = self.get_total_size()

        print(f"Directory: {self.data_dir.absolute()}")
        print(f"Files: {file_count}")
        print(f"Total size: {total_size:,} bytes ({total_size / (1024*1024):.1f} MB)")

        # Check status of expected files
        current_count = 0
        missing_count = 0
        old_count = 0

        for asset, filename in self.file_mapping.items():
            filepath = self.data_dir / filename
            info = self.get_file_info(filepath)

            if info:
                if info['age_hours'] < 24:
                    current_count += 1
                else:
                    old_count += 1
            else:
                missing_count += 1

        print(f"Expected files: {current_count} current, {old_count} old, {missing_count} missing")
        print("=" * 30)


def main():
    parser = argparse.ArgumentParser(
        description="Cleanup utility for portfolio rebalancer data files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 cleanup_data.py --list              # List all files
  python3 cleanup_data.py --summary           # Show directory summary
  python3 cleanup_data.py --remove-old        # Remove files older than 24h
  python3 cleanup_data.py --remove-old 48     # Remove files older than 48h
  python3 cleanup_data.py --remove-temp       # Remove temporary files
  python3 cleanup_data.py --clear-all         # Remove all files (with confirmation)
        """)

    parser.add_argument('--list', '-l', action='store_true',
                       help='List all files in data directory with details')
    parser.add_argument('--summary', '-s', action='store_true',
                       help='Show summary statistics')
    parser.add_argument('--remove-old', '-r', nargs='?', const=24, type=int,
                       help='Remove files older than specified hours (default: 24)')
    parser.add_argument('--remove-temp', '-t', action='store_true',
                       help='Remove temporary files')
    parser.add_argument('--clear-all', '-c', action='store_true',
                       help='Remove all files in data directory (requires confirmation)')
    parser.add_argument('--data-dir', '-d', default='data',
                       help='Data directory path (default: data)')

    args = parser.parse_args()

    # If no arguments provided, show summary by default
    if not any([args.list, args.summary, args.remove_old is not None,
                args.remove_temp, args.clear_all]):
        args.summary = True

    cleaner = DataCleaner(args.data_dir)

    try:
        if args.summary:
            cleaner.show_summary()

        if args.list:
            cleaner.list_files()

        if args.remove_old is not None:
            cleaner.remove_old_files(args.remove_old)

        if args.remove_temp:
            cleaner.remove_temp_files()

        if args.clear_all:
            cleaner.clear_all_data()

    except KeyboardInterrupt:
        print("\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
