#!/bin/bash

# Portfolio Rebalancer Runner Script
# This script activates the virtual environment and runs the portfolio rebalancer
# or other utilities with the correct Python environment.

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${RED}Error: Virtual environment not found at ./venv${NC}"
    echo -e "${YELLOW}Please create it with: python3 -m venv venv${NC}"
    exit 1
fi

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo -e "${BLUE}Activating virtual environment...${NC}"
    source venv/bin/activate
fi

# Check if dependencies are installed
if ! python -c "import pandas, requests, yaml, openpyxl" 2>/dev/null; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    pip install -r requirements.txt
fi

# Function to show usage
show_usage() {
    echo -e "${GREEN}Portfolio Rebalancer - Usage Examples:${NC}"
    echo
    echo -e "${BLUE}Main rebalancer:${NC}"
    echo "  $0 rebalance 10000 2018-08-25"
    echo "  $0 rebalance 5000 @1535173200"
    echo "  $0 rebalance 1000 25/08/2018"
    echo
    echo -e "${BLUE}Data management:${NC}"
    echo "  $0 update-data              # Update outdated data files"
    echo "  $0 update-data --force      # Force update all files"
    echo "  $0 update-data --status     # Check data file status"
    echo
    echo -e "${BLUE}Testing:${NC}"
    echo "  $0 test-dates               # Test date parsing"
    echo "  $0 test-allocations         # Test allocation logic"
    echo "  $0 test-all                 # Run all tests"
    echo
    echo -e "${BLUE}Utilities:${NC}"
    echo "  $0 cleanup --summary        # Show data directory summary"
    echo "  $0 cleanup --list          # List all data files"
    echo "  $0 cleanup --remove-temp   # Remove temporary files"
    echo
    echo -e "${BLUE}Other:${NC}"
    echo "  $0 shell                   # Open shell with venv activated"
    echo "  $0 help                    # Show this help message"
}

# Main command processing
case "${1:-}" in
    "rebalance"|"run")
        if [ $# -lt 3 ]; then
            echo -e "${RED}Error: Missing arguments${NC}"
            echo "Usage: $0 rebalance <initial_value> <start_date>"
            echo "Example: $0 rebalance 10000 2018-08-25"
            exit 1
        fi
        echo -e "${GREEN}Running portfolio rebalancer...${NC}"
        python rebalancer.py "$2" "$3"
        ;;

    "update-data"|"update")
        echo -e "${GREEN}Running data updater...${NC}"
        shift
        python update_data.py "$@"
        ;;

    "test-dates")
        echo -e "${GREEN}Running date format tests...${NC}"
        python test_dates.py
        ;;

    "test-allocations")
        echo -e "${GREEN}Running allocation tests...${NC}"
        python test_allocations.py
        ;;

    "test-all"|"test")
        echo -e "${GREEN}Running all tests...${NC}"
        echo -e "${BLUE}=== Date Format Tests ===${NC}"
        python test_dates.py
        echo
        echo -e "${BLUE}=== Allocation Tests ===${NC}"
        python test_allocations.py
        ;;

    "cleanup"|"clean")
        echo -e "${GREEN}Running data cleanup utility...${NC}"
        shift
        python cleanup_data.py "$@"
        ;;

    "shell"|"bash")
        echo -e "${GREEN}Opening shell with virtual environment activated...${NC}"
        echo -e "${YELLOW}Virtual environment: $VIRTUAL_ENV${NC}"
        echo -e "${YELLOW}Type 'exit' to return to normal shell${NC}"
        exec bash
        ;;

    "help"|"--help"|"-h")
        show_usage
        ;;

    "")
        echo -e "${YELLOW}No command specified.${NC}"
        show_usage
        ;;

    *)
        echo -e "${RED}Unknown command: $1${NC}"
        echo
        show_usage
        exit 1
        ;;
esac
