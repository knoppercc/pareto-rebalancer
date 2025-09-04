# Portfolio Rebalancer

A Python script that simulates weekly portfolio rebalancing for cryptocurrency assets (BTC, ETH, SOL) with automatic cash allocation.

## Features

- **Automatic cash allocation**: Configure only crypto percentages, cash is calculated automatically
- **Smart validation**: Prevents allocations exceeding 100%
- **Weekly rebalancing simulation** with detailed portfolio tracking
- **Flexible date formats** (Unix timestamp, ISO, DD/MM/YYYY, MM/DD/YYYY)
- **Automatic data updates** from live Excel sources

## Quick Start

```bash
# Run with the included script (recommended)
./run.sh rebalance 10000 2024-01-01

# Or manually (requires activating venv first)
source venv/bin/activate
python rebalancer.py 10000 2024-01-01
```

## Configuration

Edit `config.yaml` to set your crypto asset allocations:

```yaml
allocations:
  btc: "38.4"    # Bitcoin percentage
  eth: "20.1"    # Ethereum percentage  
  sol: "10.5"    # Solana percentage
```

### Allocation Rules

- ✅ **< 100%**: Remaining percentage automatically allocated to cash
- ✅ **= 100%**: Cash allocation set to 0%
- ❌ **> 100%**: Script exits with error

**Example**: BTC 38.4% + ETH 20.1% + SOL 10.5% = 69% → Cash automatically gets 31%

## Usage Examples

```bash
# Different date formats (all equivalent)
./run.sh rebalance 10000 @1535173200    # Unix timestamp
./run.sh rebalance 10000 2024-01-01     # ISO format
./run.sh rebalance 10000 01/01/2024     # MM/DD/YYYY
./run.sh rebalance 10000 01/01/24       # 2-digit year

# Data management
./run.sh update-data --status           # Check data status
./run.sh cleanup --summary              # View data summary
```

## Sample Output

```
Info: Automatically allocating 31.0% to cash
INITIAL 2024-01-01 | Total: $10,000.00 | BTC: 0.227 coins, $3,840.00 (38.4%) | ETH: 0.854 coins, $2,010.00 (20.1%) | SOL: 9.588 coins, $1,050.00 (10.5%) | CASH: $3,100.00 (31.0%)
REBALANCE 2024-01-08 | Total: $10,114.87 | BTC: 0.216 coins, $3,884.11 (38.4%) | ETH: 0.871 coins, $2,033.09 (20.1%) | SOL: 10.861 coins, $1,062.06 (10.5%) | CASH: $3,135.61 (31.0%)
```

## Setup

**Prerequisites**: Python 3.7+

1. **Clone and setup**:
   ```bash
   git clone <repository>
   cd pareto-rebalancer
   ```

2. **Run** (automatic setup):
   ```bash
   ./run.sh rebalance 10000 2024-01-01
   ```
   
   The script automatically:
   - Creates virtual environment if needed
   - Installs dependencies
   - Downloads/updates data files

## Available Commands

```bash
./run.sh rebalance <amount> <date>      # Run portfolio simulation
./run.sh update-data                    # Update price data
./run.sh test-all                       # Run all tests
./run.sh cleanup --summary              # Data management
./run.sh help                           # Show all options
```

## Development

For detailed development information, testing guidelines, and advanced usage, see [DEVELOPMENT.md](DEVELOPMENT.md).