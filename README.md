# Portfolio Rebalancer

A Python script that simulates weekly portfolio rebalancing for cryptocurrency assets (BTC, ETH, SOL) and cash based on configured target allocations.

## Features

- Reads historical price data from CSV files
- Configurable asset allocation percentages via YAML
- Weekly rebalancing simulation
- Detailed output showing portfolio value and asset holdings over time

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure your data files are in the `data/` directory:
   - `bitcoin.xlsx - 0.csv`
   - `ethereum.xlsx - 0.csv`
   - `solana.xlsx - 0.csv`

3. Configure your desired allocations in `config.yaml`

## Usage

```bash
python3 rebalancer.py <initial_value> <start_date_unix_timestamp>
```

### Arguments

- `initial_value`: Starting portfolio value in USD (e.g., 10000)
- `start_date_unix_timestamp`: Start date as Unix timestamp in seconds since epoch

### Example

```bash
# Start with $10,000 on August 25, 2018
python3 rebalancer.py 10000 1535173200
```

## Configuration

Edit `config.yaml` to set your desired asset allocations:

```yaml
allocations:
  btc: "38.4"    # Bitcoin percentage
  eth: "20.1"    # Ethereum percentage  
  sol: "10.5"    # Solana percentage
  cash: "30.9"   # Cash percentage
```

Note: Percentages should sum to approximately 100%.

## Output

The script outputs one line per week showing:
- Date and action (INITIAL/REBALANCE)
- Total portfolio value
- For each asset: number of coins held, USD value, and percentage of portfolio

Example output:
```
INITIAL 2018-08-25 | Total: $9,990.00 | BTC: 0.567779 coins, $3,840.00 (38.4%) | ETH: 7.187659 coins, $2,010.00 (20.1%) | SOL: 1351.666944 coins, $1,050.00 (10.5%) | CASH: $3,090.00 (30.9%)
REBALANCE 2018-09-01 | Total: $10,336.64 | BTC: 0.552357 coins, $3,973.24 (38.4%) | ETH: 7.041843 coins, $2,079.74 (20.1%) | SOL: 1398.568369 coins, $1,086.43 (10.5%) | CASH: $3,197.22 (30.9%)
```

## Data Format

CSV files should contain the following columns:
- `timeOpen`: Opening timestamp in milliseconds
- `priceClose`: Closing price in USD
- Other columns are ignored

## Converting Dates to Unix Timestamps

You can use online converters or Python:

```python
from datetime import datetime
dt = datetime(2018, 8, 25)  # Year, month, day
timestamp = int(dt.timestamp())
print(timestamp)  # 1535173200
```
