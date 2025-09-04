# Portfolio Rebalancer

A Python script that simulates weekly portfolio rebalancing for cryptocurrency assets (BTC, ETH, SOL) and cash based on configured target allocations.

Vibe coded with Zed & Claude Sonnet 4.

## Features

- Reads historical price data from CSV files
- Configurable asset allocation percentages via YAML
- Weekly rebalancing simulation
- Detailed output showing portfolio value and asset holdings over time

## Setup

1. **Virtual Environment (Recommended):**
```bash
# Virtual environment is already set up in venv/
# Use the run script for easy execution:
./run.sh help
```

2. **Manual Installation (Alternative):**
```bash
# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

   Required packages:
   - `PyYAML` - YAML configuration file parsing
   - `requests` - HTTP requests for downloading data
   - `pandas` - Excel to CSV conversion
   - `openpyxl` - Excel file reading

3. **Data Management:**
   - The script will automatically download and update data files when needed
   - Files are fetched from Excel sources and converted to CSV automatically
   - Data is considered outdated after 24 hours

4. **Configuration:**
   - Configure your desired crypto asset allocations in `config.yaml`
   - Cash allocation is handled automatically (see Configuration section)

## Usage

### Quick Start (Recommended)

Use the `run.sh` script for simplified execution:

```bash
# Run portfolio rebalancer
./run.sh rebalance 10000 2018-08-25

# Update data files
./run.sh update-data --status

# Test date parsing
./run.sh test-dates

# Show all options
./run.sh help
```

### Direct Python Usage

```bash
# Activate virtual environment first
source venv/bin/activate

# Then run scripts directly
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
# Using run.sh (recommended)
./run.sh rebalance 10000 @1535173200    # Unix timestamp
./run.sh rebalance 10000 2018-08-25     # ISO format
./run.sh rebalance 10000 25/08/2018     # DD/MM/YYYY
./run.sh rebalance 10000 08/25/2018     # MM/DD/YYYY (US)
./run.sh rebalance 10000 25/08/18       # 2-digit year

# Direct Python usage (after activating venv)
python3 rebalancer.py 10000 @1535173200    # Unix timestamp
python3 rebalancer.py 10000 2018-08-25     # ISO format
python3 rebalancer.py 10000 25/08/2018     # DD/MM/YYYY
python3 rebalancer.py 10000 08/25/2018     # MM/DD/YYYY (US)
python3 rebalancer.py 10000 25/08/18       # 2-digit year
```

## Configuration

Edit `config.yaml` to set your desired crypto asset allocations:

```yaml
allocations:
  btc: "38.4"    # Bitcoin percentage
  eth: "20.1"    # Ethereum percentage
  sol: "10.5"    # Solana percentage
```

### Allocation Rules

- **Cash is automatically allocated**: The remainder after crypto allocations is automatically assigned to cash
- **Total must not exceed 100%**: If crypto allocations exceed 100%, the script will exit with an error
- **Example**: If crypto assets total 69%, cash will automatically be allocated 31%

### Validation

- ✅ **< 100%**: Remaining percentage automatically allocated to cash (displays info message)
- ✅ **= 100%**: Cash allocation set to 0%
- ❌ **> 100%**: Script exits with error message

You no longer need to manually specify cash allocation - it's calculated automatically!

## Output

The script first shows an info message about automatic cash allocation, then outputs one line per week showing:
- Date and action (INITIAL/REBALANCE)
- Total portfolio value
- For each asset: number of coins held, USD value, and percentage of portfolio

Example output:
```
Info: Automatically allocating 31.0% to cash
INITIAL 2018-08-25 | Total: $9,990.00 | BTC: 0.567779 coins, $3,840.00 (38.4%) | ETH: 7.187659 coins, $2,010.00 (20.1%) | SOL: 1351.666944 coins, $1,050.00 (10.5%) | CASH: $3,090.00 (31.0%)
REBALANCE 2018-09-01 | Total: $10,336.64 | BTC: 0.552357 coins, $3,973.24 (38.4%) | ETH: 7.041843 coins, $2,079.74 (20.1%) | SOL: 1398.568369 coins, $1,086.43 (10.5%) | CASH: $3,197.22 (31.0%)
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

## Data Management

### Automatic Updates

The script automatically checks for outdated data files (older than 24 hours) and downloads fresh Excel data, converting it to CSV format from:
- Bitcoin: https://img.bgstatic.com/multiLang/coinHistory/bitcoin.xlsx
- Ethereum: https://img.bgstatic.com/multiLang/coinHistory/ethereum.xlsx
- Solana: https://img.bgstatic.com/multiLang/coinHistory/solana.xlsx

The downloaded Excel files are automatically converted to CSV format for processing.

### Manual Data Updates

Use the standalone data updater:

```bash
# Using run.sh (recommended)
./run.sh update-data              # Update outdated files
./run.sh update-data --force      # Force update all files
./run.sh update-data --status     # Check file status

# Direct Python usage (after activating venv)
python3 update_data.py            # Update outdated files
python3 update_data.py --force    # Force update all files
python3 update_data.py --status   # Check file status
python3 update_data.py --max-age 12  # Update files older than 12 hours
```

### Data Cleanup

Use the cleanup utility to manage data files:

```bash
# Using run.sh (recommended)
./run.sh cleanup --summary        # Show data directory summary
./run.sh cleanup --list          # List all files with details
./run.sh cleanup --remove-temp   # Remove temporary files

# Direct Python usage (after activating venv)
python3 cleanup_data.py --summary     # Show data directory summary
python3 cleanup_data.py --list        # List all files with details
python3 cleanup_data.py --remove-temp # Remove old temporary files
python3 cleanup_data.py --remove-old 48  # Remove files older than 48 hours
python3 cleanup_data.py --clear-all   # Clear all data files (with confirmation)
```

## Testing

### All Tests

Run all tests at once:

```bash
# Using run.sh (recommended)
./run.sh test-all

# Direct Python usage (after activating venv)
python3 test_dates.py
python3 test_allocations.py
```

### Date Format Testing

A test script is provided to demonstrate the flexible date parsing:

```bash
# Using run.sh (recommended)
./run.sh test-dates

# Direct Python usage (after activating venv)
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

### Allocation Testing

Comprehensive tests for the automatic cash allocation and validation features:

```bash
# Using run.sh (recommended)
./run.sh test-allocations

# Direct Python usage (after activating venv)
python3 test_allocations.py
```

This script tests:
- ✅ **Automatic cash allocation** when crypto assets < 100%
- ✅ **Zero cash allocation** when crypto assets = 100% 
- ✅ **Error handling** when crypto assets > 100%
- ✅ **Edge cases** (small percentages, decimal precision)
- ✅ **Backward compatibility** with explicit cash allocation
- ✅ **Validation** of explicit allocations exceeding 100%

The allocation tests ensure that the new automatic cash allocation feature works correctly in all scenarios.

## Virtual Environment

The project uses a Python virtual environment located in `venv/`. The `run.sh` script automatically:
- Activates the virtual environment
- Installs dependencies if needed
- Runs the requested command

### Manual Virtual Environment Management

```bash
# Activate virtual environment
source venv/bin/activate

# Install/update dependencies
pip install -r requirements.txt

# Deactivate when done
deactivate
```
