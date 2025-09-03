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
python3 rebalancer.py <initial_value> <start_date>
```

### Arguments

- `initial_value`: Starting portfolio value in USD (e.g., 10000)
- `start_date`: Start date in various formats (see examples below)

### Date Format Options

The script accepts dates in multiple formats:

- **Unix timestamp**: Prefix with `@` (e.g., `@1535173200`)
- **ISO format**: `YYYY-MM-DD` (e.g., `2018-08-25`)
- **DD/MM/YYYY**: Day/Month/Year format (e.g., `25/08/2018`)
- **MM/DD/YYYY**: Month/Day/Year format (US locale, e.g., `08/25/2018`)
- **2-digit years**: Also supported (e.g., `25/08/18` or `08/25/18`)

The script automatically detects your system locale to distinguish between DD/MM and MM/DD formats. When ambiguous, it uses intelligent parsing (e.g., if day > 12, assumes DD/MM format).

### Examples

```bash
# Start with $10,000 on August 25, 2018 (different formats)
python3 rebalancer.py 10000 @1535173200    # Unix timestamp
python3 rebalancer.py 10000 2018-08-25     # ISO format
python3 rebalancer.py 10000 25/08/2018     # DD/MM/YYYY
python3 rebalancer.py 10000 08/25/2018     # MM/DD/YYYY (US)
python3 rebalancer.py 10000 25/08/18       # 2-digit year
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

## Date Format Notes

- **Locale Detection**: The script uses your system locale to distinguish between DD/MM and MM/DD formats
- **Ambiguous Dates**: When a date could be interpreted either way (e.g., `01/02/2018`), the script uses locale-based parsing
- **Error Handling**: Clear error messages are provided for invalid or ambiguous dates
- **2-digit Years**: Years 00-49 are interpreted as 20xx, years 50-99 as 19xx

### Converting Dates Manually

If you need to convert dates to Unix timestamps manually:

```python
from datetime import datetime
dt = datetime(2018, 8, 25)  # Year, month, day
timestamp = int(dt.timestamp())
print(timestamp)  # 1535173200
```

## Testing

A test script is provided to demonstrate the flexible date parsing:

```bash
python3 test_dates.py
```

This script shows:
- How different date formats resolve to the same timestamp
- Error handling for invalid dates
- Usage examples for all supported formats

The test confirms that all these date formats work correctly:
- `@1535173200` (Unix timestamp)
- `2018-08-25` (ISO format)
- `25/08/2018` and `08/25/2018` (DD/MM or MM/DD)
- `25/08/18` and `08/25/18` (2-digit years)
