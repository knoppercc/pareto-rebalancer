# Development Documentation

This document contains detailed technical information, testing procedures, and development guidelines for the Portfolio Rebalancer.

## Table of Contents

- [Architecture](#architecture)
- [Testing](#testing)
- [Date Format Handling](#date-format-handling)
- [Data Management](#data-management)
- [Virtual Environment](#virtual-environment)
- [Allocation Logic](#allocation-logic)
- [Contributing](#contributing)

## Architecture

### Core Components

- `rebalancer.py` - Main portfolio rebalancing engine
- `config.yaml` - User configuration for asset allocations
- `update_data.py` - Data fetching and updating utility
- `cleanup_data.py` - Data management and cleanup utility
- `test_dates.py` - Date parsing validation tests
- `test_allocations.py` - Allocation logic tests
- `run.sh` - Main execution wrapper script

### Dependencies

Required Python packages (see `requirements.txt`):
- `PyYAML` - YAML configuration file parsing
- `requests` - HTTP requests for downloading data
- `pandas` - Excel to CSV conversion
- `openpyxl` - Excel file reading

### Data Sources

The script automatically downloads data from:
- Bitcoin: https://img.bgstatic.com/multiLang/coinHistory/bitcoin.xlsx
- Ethereum: https://img.bgstatic.com/multiLang/coinHistory/ethereum.xlsx
- Solana: https://img.bgstatic.com/multiLang/coinHistory/solana.xlsx

## Testing

### Running Tests

```bash
# All tests
./run.sh test-all

# Individual test suites
./run.sh test-dates        # Date parsing tests
./run.sh test-allocations  # Allocation logic tests

# Direct execution (requires venv activation)
source venv/bin/activate
python test_dates.py
python test_allocations.py
```

### Date Format Testing

The `test_dates.py` script validates:

- **Format Support**: Unix timestamp, ISO, DD/MM/YYYY, MM/DD/YYYY, 2-digit years
- **Locale Detection**: Automatic system locale detection for ambiguous dates
- **Error Handling**: Invalid dates, malformed timestamps, unsupported formats
- **Consistency**: All formats resolve to consistent timestamps

**Test Coverage**:
```
@1535173200  -> 1535173200 -> 2018-08-25 00:00:00
2018-08-25   -> 1535173200 -> 2018-08-25 00:00:00
25/08/2018   -> 1535173200 -> 2018-08-25 00:00:00
08/25/2018   -> 1535173200 -> 2018-08-25 00:00:00
25/08/18     -> 1535173200 -> 2018-08-25 00:00:00
08/25/18     -> 1535173200 -> 2018-08-25 00:00:00
```

### Allocation Testing

The `test_allocations.py` script provides comprehensive testing for:

1. **Automatic Cash Allocation** (< 100%)
   - Verifies remainder is allocated to cash
   - Tests info message display
   - Validates decimal conversion

2. **Exact 100% Allocation**
   - Ensures cash is set to 0%
   - Validates total allocation integrity

3. **Over 100% Error Handling**
   - Confirms script exits with proper error code
   - Tests error message accuracy

4. **Edge Cases**
   - Small percentages (0.1%, 0.05%)
   - Large percentages (99.9%)
   - Decimal precision (33.333%)

5. **Backward Compatibility**
   - Explicit cash allocation still works
   - Validation includes explicit cash in totals

6. **Validation Scenarios**
   - Explicit allocations exceeding 100%
   - Mixed auto/explicit allocation handling

## Date Format Handling

### Supported Formats

| Format | Example | Description |
|--------|---------|-------------|
| Unix Timestamp | `@1535173200` | Seconds since epoch (prefix with @) |
| ISO Format | `2018-08-25` | YYYY-MM-DD format |
| DD/MM/YYYY | `25/08/2018` | Day/Month/Year (most locales) |
| MM/DD/YYYY | `08/25/2018` | Month/Day/Year (US locale) |
| 2-digit Year | `25/08/18` or `08/25/18` | Supports both formats |

### Parsing Logic

1. **Epoch Detection**: Strings starting with `@` are parsed as Unix timestamps
2. **ISO Detection**: YYYY-MM-DD pattern matching
3. **Locale Detection**: System locale used to distinguish DD/MM vs MM/DD
4. **Intelligent Parsing**: When day > 12, assumes DD/MM format
5. **2-digit Year Handling**: 00-49 → 20xx, 50-99 → 19xx

### Error Handling

```python
# Invalid examples that trigger errors
"15/15/2018"    # Both day and month > 12
"@abc123"       # Invalid timestamp
"not-a-date"    # Unsupported format
"32/01/2018"    # Invalid day
```

### Manual Conversion

```python
from datetime import datetime
dt = datetime(2018, 8, 25)  # Year, month, day
timestamp = int(dt.timestamp())
print(timestamp)  # 1535173200
```

## Data Management

### Automatic Updates

- **Update Frequency**: Files older than 24 hours are automatically refreshed
- **Format Conversion**: Excel files automatically converted to CSV
- **Error Handling**: Graceful fallback to existing files on download failure

### Manual Data Operations

```bash
# Data status and updates
./run.sh update-data              # Update outdated files
./run.sh update-data --force      # Force update all files
./run.sh update-data --status     # Check file status
./run.sh update-data --max-age 12 # Custom age threshold

# Data cleanup
./run.sh cleanup --summary        # Directory summary
./run.sh cleanup --list          # Detailed file listing
./run.sh cleanup --remove-temp   # Remove temporary files
./run.sh cleanup --remove-old 48 # Remove files older than 48h
./run.sh cleanup --clear-all     # Clear all data (with confirmation)
```

### Data File Format

CSV files must contain:
- `timeOpen`: Opening timestamp in milliseconds
- `priceClose`: Closing price in USD
- Other columns are ignored

Example CSV structure:
```csv
timeOpen,priceClose,priceHigh,priceLow,priceOpen,volume
1535155200000,6789.12,6850.00,6720.00,6800.00,12345
```

## Virtual Environment

### Automatic Management (Recommended)

The `run.sh` script handles virtual environment automatically:
- Detects if venv exists
- Activates environment
- Installs dependencies if missing
- Runs commands in proper context

### Manual Management

```bash
# Create virtual environment (if not exists)
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run scripts
python rebalancer.py 10000 2024-01-01

# Deactivate when done
deactivate
```

### Environment Variables

No special environment variables required. All configuration is handled through:
- `config.yaml` - User allocations
- Command line arguments - Portfolio value and dates
- Automatic locale detection - Date format preferences

## Allocation Logic

### Core Algorithm

1. **Load Configuration**: Parse YAML and validate percentages
2. **Cash Calculation**: 
   - If no explicit cash: `cash = 100% - sum(crypto_percentages)`
   - If explicit cash: validate `sum(all_percentages) <= 100%`
3. **Initial Allocation**: Convert USD amounts to coin quantities
4. **Weekly Rebalancing**: Recalculate target allocations and adjust holdings

### Validation Rules

```python
# Automatic cash allocation
crypto_total = 69.0%  # btc + eth + sol
cash_auto = 31.0%     # 100% - 69%

# Error conditions
if crypto_total > 100.0:
    sys.exit("Error: Allocations exceed 100%")

# Explicit cash validation
if explicit_cash and (crypto_total + cash_explicit) > 100.0:
    sys.exit("Error: Total allocations exceed 100%")
```

### Rebalancing Process

1. **Calculate Current Values**: Get current prices and portfolio value
2. **Determine Target Values**: Apply allocation percentages to total value
3. **Rebalance Holdings**: 
   - Sell overweight assets
   - Buy underweight assets
   - Maintain target percentages

### Price Data Handling

- **Missing Dates**: Uses closest available timestamp
- **Cash Price**: Always $1.00
- **Crypto Prices**: Fetched from historical data
- **Timezone**: All calculations in UTC

## Contributing

### Code Style

- **Python**: Follow PEP 8 guidelines
- **Functions**: Include docstrings with purpose and parameters
- **Error Handling**: Provide clear, actionable error messages
- **Comments**: Explain complex logic, not obvious operations

### Adding New Assets

1. **Update Data Sources**: Add new Excel URL to `data_urls` dictionary
2. **Update File Mapping**: Add CSV filename mapping
3. **Update Configuration**: Add asset to example `config.yaml`
4. **Update Tests**: Add asset to test configurations
5. **Update Documentation**: Add asset to README examples

### Testing Guidelines

- **New Features**: Must include comprehensive tests
- **Edge Cases**: Test boundary conditions and error scenarios  
- **Backward Compatibility**: Ensure existing functionality still works
- **Error Handling**: Test all error paths and exit conditions

### Debugging

```bash
# Verbose output for debugging
python rebalancer.py 1000 2024-01-01 2>&1 | tee debug.log

# Test specific scenarios
python test_allocations.py  # Allocation debugging
python test_dates.py        # Date parsing debugging

# Data validation
./run.sh update-data --status  # Check data integrity
./run.sh cleanup --list       # Examine data files
```

### Performance Considerations

- **Data Caching**: Files cached for 24 hours to reduce API calls
- **Memory Usage**: CSV data loaded into memory for fast access
- **Network**: Automatic retries with timeout handling
- **File I/O**: Temporary files cleaned up automatically

### Security Notes

- **No API Keys**: Uses public data sources only
- **File Permissions**: Temporary files created with appropriate permissions
- **Input Validation**: All user inputs validated before processing
- **Error Information**: No sensitive data exposed in error messages