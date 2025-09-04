#!/usr/bin/env python3
"""
Portfolio Rebalancing Script

Reads CSV data for BTC, ETH, SOL and performs weekly rebalancing
based on configured allocations.
"""

import argparse
import csv
import yaml
from datetime import datetime, timedelta
from pathlib import Path
import sys
import locale
import re
import requests
import os
import time
import pandas as pd


class PortfolioRebalancer:
    def __init__(self, config_path="config.yaml", data_dir="data"):
        self.config_path = config_path
        self.data_dir = Path(data_dir)
        self.price_data = {}
        self.allocations = {}
        self.data_urls = {
            'btc': 'https://img.bgstatic.com/multiLang/coinHistory/bitcoin.xlsx',
            'eth': 'https://img.bgstatic.com/multiLang/coinHistory/ethereum.xlsx',
            'sol': 'https://img.bgstatic.com/multiLang/coinHistory/solana.xlsx'
        }

    def parse_date(self, date_str):
        """Parse date from various formats and return Unix timestamp"""
        date_str = date_str.strip()

        # Handle epoch timestamp (prefixed with @)
        if date_str.startswith('@'):
            try:
                return int(date_str[1:])
            except ValueError:
                raise ValueError(f"Invalid epoch timestamp: {date_str}")

        # Handle YYYY-MM-DD format
        if re.match(r'^\d{4}-\d{1,2}-\d{1,2}$', date_str):
            try:
                dt = datetime.strptime(date_str, '%Y-%m-%d')
                return int(dt.timestamp())
            except ValueError:
                raise ValueError(f"Invalid date format: {date_str}")

        # Handle DD/MM/YYYY and MM/DD/YYYY formats
        date_parts = re.findall(r'\d+', date_str)
        if len(date_parts) == 3:
            part1, part2, part3 = map(int, date_parts)

            # Determine if it's a 2-digit or 4-digit year
            if part3 < 100:
                # 2-digit year, assume 20xx if < 50, 19xx if >= 50
                year = 2000 + part3 if part3 < 50 else 1900 + part3
            else:
                year = part3

            # Try to determine locale-based format
            try:
                system_locale = locale.getlocale()[0]
                if system_locale and ('US' in system_locale or 'en_US' in system_locale):
                    # US format: MM/DD/YYYY
                    month, day = part1, part2
                else:
                    # Most other locales: DD/MM/YYYY
                    day, month = part1, part2
            except:
                # Default to DD/MM/YYYY if locale detection fails
                day, month = part1, part2

            # Validate and swap if necessary
            if month > 12 and day <= 12:
                # month > 12 means it must be DD/MM format
                day, month = month, day
            elif day > 12 and month <= 12:
                # day > 12 means it must be MM/DD format
                pass  # already correct
            elif month > 12 and day > 12:
                raise ValueError(f"Invalid date: {date_str} (both day and month > 12)")

            try:
                dt = datetime(year, month, day)
                return int(dt.timestamp())
            except ValueError as e:
                raise ValueError(f"Invalid date: {date_str} - {str(e)}")

        raise ValueError(f"Unsupported date format: {date_str}. Use @timestamp, YYYY-MM-DD, DD/MM/YYYY, or MM/DD/YYYY")

    def is_file_outdated(self, filepath, max_age_hours=24):
        """Check if a file is older than max_age_hours"""
        if not filepath.exists():
            return True

        file_age = time.time() - filepath.stat().st_mtime
        max_age_seconds = max_age_hours * 3600
        return file_age > max_age_seconds

    def download_data_file(self, asset, url):
        """Download Excel file and convert to CSV for the given asset"""
        print(f"Downloading {asset.upper()} data from {url}...")

        try:
            # Create data directory if it doesn't exist
            self.data_dir.mkdir(exist_ok=True)

            # Download the Excel file
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Determine the filename based on asset
            filename_mapping = {
                'btc': 'bitcoin.xlsx - 0.csv',
                'eth': 'ethereum.xlsx - 0.csv',
                'sol': 'solana.xlsx - 0.csv'
            }

            filename = filename_mapping.get(asset)
            if not filename:
                raise ValueError(f"Unknown asset: {asset}")

            csv_filepath = self.data_dir / filename

            # Create a temporary Excel file path
            temp_excel_path = self.data_dir / f"temp_{asset}.xlsx"

            # Save the Excel file temporarily
            with open(temp_excel_path, 'wb') as f:
                f.write(response.content)

            # Convert Excel to CSV using pandas
            print(f"Converting {asset.upper()} Excel file to CSV...")
            df = pd.read_excel(temp_excel_path, engine='openpyxl')
            df.to_csv(csv_filepath, index=False)

            # Clean up temporary Excel file
            temp_excel_path.unlink()

            print(f"Successfully downloaded and converted {asset.upper()} data to {csv_filepath}")
            return True

        except requests.RequestException as e:
            print(f"Error downloading {asset.upper()} data: {e}")
            return False
        except pd.errors.EmptyDataError as e:
            print(f"Error: Downloaded {asset.upper()} file appears to be empty or invalid")
            return False
        except Exception as e:
            print(f"Unexpected error downloading {asset.upper()} data: {e}")
            return False

    def update_data_files(self):
        """Update data files if they are outdated"""
        file_mapping = {
            'btc': 'bitcoin.xlsx - 0.csv',
            'eth': 'ethereum.xlsx - 0.csv',
            'sol': 'solana.xlsx - 0.csv'
        }

        updated_any = False

        for asset, filename in file_mapping.items():
            filepath = self.data_dir / filename

            if self.is_file_outdated(filepath):
                print(f"{asset.upper()} data file is outdated or missing, updating...")
                url = self.data_urls[asset]

                if self.download_data_file(asset, url):
                    updated_any = True
                else:
                    print(f"Warning: Failed to update {asset.upper()} data file")
                    if not filepath.exists():
                        print(f"Error: {filepath} does not exist and could not be downloaded")
                        return False
            else:
                print(f"{asset.upper()} data file is up to date")

        if updated_any:
            print("Data files updated successfully")

        return True

    def load_config(self):
        """Load allocation configuration from YAML file"""
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        # Check if cash is explicitly set
        has_explicit_cash = 'cash' in config['allocations']

        if has_explicit_cash:
            # If cash is explicitly set, validate total doesn't exceed 100%
            total = 0
            for asset, percentage in config['allocations'].items():
                pct = float(percentage)
                self.allocations[asset] = pct / 100.0  # Convert to decimal
                total += pct

            if total > 100.0:
                print(f"Error: Asset allocations sum to {total}%, which exceeds 100%")
                sys.exit(1)
        else:
            # Calculate total percentage for non-cash assets
            total = 0
            crypto_allocations = {}

            for asset, percentage in config['allocations'].items():
                pct = float(percentage)
                crypto_allocations[asset] = pct
                total += pct

            # Validate total percentage
            if total > 100.0:
                print(f"Error: Asset allocations sum to {total}%, which exceeds 100%")
                sys.exit(1)

            # Set crypto allocations
            for asset, pct in crypto_allocations.items():
                self.allocations[asset] = pct / 100.0  # Convert to decimal

            # Auto-allocate remaining percentage to cash
            cash_percentage = 100.0 - total
            if cash_percentage > 0:
                self.allocations['cash'] = cash_percentage / 100.0
                print(f"Info: Automatically allocating {cash_percentage:.1f}% to cash")
            else:
                # If total is exactly 100%, no cash allocation
                self.allocations['cash'] = 0.0

    def load_price_data(self):
        """Load price data from CSV files, updating them if necessary"""
        # First, check and update data files if needed
        if not self.update_data_files():
            print("Failed to update data files")
            sys.exit(1)

        file_mapping = {
            'btc': 'bitcoin.xlsx - 0.csv',
            'eth': 'ethereum.xlsx - 0.csv',
            'sol': 'solana.xlsx - 0.csv'
        }

        for asset, filename in file_mapping.items():
            filepath = self.data_dir / filename
            if not filepath.exists():
                print(f"Error: {filepath} not found")
                sys.exit(1)

            self.price_data[asset] = {}
            with open(filepath, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Convert timestamp from milliseconds to seconds
                    timestamp = int(row['timeOpen']) // 1000
                    close_price = float(row['priceClose'])
                    self.price_data[asset][timestamp] = close_price

    def get_price_at_date(self, asset, target_timestamp):
        """Get the closest price for an asset at a given timestamp"""
        if asset == 'cash':
            return 1.0  # Cash is always $1

        if asset not in self.price_data:
            return None

        # Find the closest timestamp (prefer same day or earlier)
        closest_ts = None
        min_diff = float('inf')

        for ts in self.price_data[asset].keys():
            diff = abs(ts - target_timestamp)
            if diff < min_diff:
                min_diff = diff
                closest_ts = ts

        return self.price_data[asset][closest_ts] if closest_ts else None

    def get_date_range(self):
        """Get the earliest and latest dates available in all datasets"""
        all_dates = []
        for asset_data in self.price_data.values():
            if asset_data:
                all_dates.extend(asset_data.keys())

        if not all_dates:
            return None, None

        return min(all_dates), max(all_dates)

    def initial_allocation(self, portfolio_value, start_timestamp):
        """Perform initial allocation of portfolio"""
        holdings = {}

        for asset, allocation_pct in self.allocations.items():
            allocated_value = portfolio_value * allocation_pct

            if asset == 'cash':
                holdings[asset] = allocated_value  # Cash holdings in USD
            else:
                price = self.get_price_at_date(asset, start_timestamp)
                if price is None:
                    print(f"Error: No price data for {asset} at {start_timestamp}")
                    sys.exit(1)
                holdings[asset] = allocated_value / price  # Number of coins

        return holdings

    def calculate_portfolio_value(self, holdings, timestamp):
        """Calculate total portfolio value at given timestamp"""
        total_value = 0
        current_values = {}

        for asset, amount in holdings.items():
            if asset == 'cash':
                value = amount  # Cash is always face value
            else:
                price = self.get_price_at_date(asset, timestamp)
                if price is None:
                    print(f"Error: No price data for {asset} at {timestamp}")
                    return None, None
                value = amount * price

            current_values[asset] = value
            total_value += value

        return total_value, current_values

    def rebalance_portfolio(self, holdings, timestamp):
        """Rebalance portfolio to target allocations"""
        current_total, current_values = self.calculate_portfolio_value(holdings, timestamp)

        if current_total is None:
            return None

        # Calculate target values
        target_values = {}
        for asset, allocation_pct in self.allocations.items():
            target_values[asset] = current_total * allocation_pct

        # Rebalance
        new_holdings = {}
        for asset in self.allocations.keys():
            target_value = target_values[asset]

            if asset == 'cash':
                new_holdings[asset] = target_value
            else:
                price = self.get_price_at_date(asset, timestamp)
                new_holdings[asset] = target_value / price

        return new_holdings

    def format_output(self, holdings, timestamp, is_initial=False):
        """Format output line showing current allocations"""
        total_value, current_values = self.calculate_portfolio_value(holdings, timestamp)
        date_str = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d')

        if is_initial:
            action = "INITIAL"
        else:
            action = "REBALANCE"

        output_parts = [f"{action} {date_str} | Total: ${total_value:,.2f}"]

        for asset in ['btc', 'eth', 'sol', 'cash']:
            if asset in holdings:
                value = current_values[asset]
                percentage = (value / total_value) * 100

                if asset == 'cash':
                    output_parts.append(f"{asset.upper()}: ${value:,.2f} ({percentage:.1f}%)")
                else:
                    coins = holdings[asset]
                    output_parts.append(f"{asset.upper()}: {coins:.6f} coins, ${value:,.2f} ({percentage:.1f}%)")

        return " | ".join(output_parts)

    def run_simulation(self, initial_value, start_timestamp):
        """Run the full portfolio simulation"""
        self.load_config()
        print("Checking for data updates...")
        self.load_price_data()

        # Initial allocation
        holdings = self.initial_allocation(initial_value, start_timestamp)
        print(self.format_output(holdings, start_timestamp, is_initial=True))

        # Get the date range available in the data
        earliest_date, latest_date = self.get_date_range()

        if earliest_date is None:
            print("Error: No price data available")
            return

        # Weekly rebalancing
        current_timestamp = start_timestamp
        week_seconds = 7 * 24 * 60 * 60  # 7 days in seconds

        # Continue until we reach the end of available data
        while current_timestamp + week_seconds <= latest_date:
            current_timestamp += week_seconds

            # Rebalance portfolio
            new_holdings = self.rebalance_portfolio(holdings, current_timestamp)

            if new_holdings is None:
                print(f"Error: Could not rebalance at timestamp {current_timestamp}")
                break

            holdings = new_holdings
            print(self.format_output(holdings, current_timestamp))


def main():
    parser = argparse.ArgumentParser(
        description='Portfolio Rebalancing Simulation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Date format examples:
  @1535173200        Unix timestamp (seconds since epoch)
  2018-08-25         YYYY-MM-DD format
  25/08/2018         DD/MM/YYYY format (most locales)
  08/25/2018         MM/DD/YYYY format (US locale)
  25/08/18           DD/MM/YY format (2-digit year)
  08/25/18           MM/DD/YY format (2-digit year)
        """)
    parser.add_argument('initial_value', type=float,
                       help='Initial portfolio value in USD')
    parser.add_argument('start_date', type=str,
                       help='Start date in various formats (see examples below)')

    args = parser.parse_args()

    rebalancer = PortfolioRebalancer()

    try:
        start_timestamp = rebalancer.parse_date(args.start_date)
        rebalancer.run_simulation(args.initial_value, start_timestamp)
    except ValueError as e:
        print(f"Error parsing date: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
