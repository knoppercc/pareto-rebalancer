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


class PortfolioRebalancer:
    def __init__(self, config_path="config.yaml", data_dir="data"):
        self.config_path = config_path
        self.data_dir = Path(data_dir)
        self.price_data = {}
        self.allocations = {}

    def load_config(self):
        """Load allocation configuration from YAML file"""
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        total = 0
        for asset, percentage in config['allocations'].items():
            pct = float(percentage)
            self.allocations[asset] = pct / 100.0  # Convert to decimal
            total += pct

        if abs(total - 100.0) > 0.01:  # Allow small floating point errors
            print(f"Warning: Allocations sum to {total}%, not 100%")

    def load_price_data(self):
        """Load price data from CSV files"""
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
    parser = argparse.ArgumentParser(description='Portfolio Rebalancing Simulation')
    parser.add_argument('initial_value', type=float,
                       help='Initial portfolio value in USD')
    parser.add_argument('start_date', type=int,
                       help='Start date as Unix timestamp (seconds since epoch)')

    args = parser.parse_args()

    rebalancer = PortfolioRebalancer()
    rebalancer.run_simulation(args.initial_value, args.start_date)


if __name__ == '__main__':
    main()
