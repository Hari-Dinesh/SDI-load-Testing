# SDI Load Testing Tool

A Python application for creating orders in the SDI system for load testing purposes with both serial and parallel execution capabilities.

## Structure

The application is now organized into modular components:

- **`main.py`** - Main entry point with command-line interface
- **`login.py`** - Authentication module for handling login functionality
- **`orders.py`** - Order creation module for handling order operations
- **`test_parallel.py`** - Test script for parallel order creation

## Usage

### Basic Usage
```bash
python3 main.py orders
```

### Create Multiple Orders (Serial)
```bash
python3 main.py orders 10
python3 main.py orders 100
```

### Create Multiple Orders (Parallel - Load Testing)
```bash
python3 main.py orders 100 --parallel
python3 main.py orders 100 --parallel --workers 20
```

### Help
```bash
python3 main.py help
```

## Features

- **Modular Design**: Separated login and order functionality into different modules
- **Command Line Interface**: Easy to use CLI for triggering order creation
- **Flexible Order Count**: Create single or multiple orders as needed
- **Parallel Processing**: Create orders concurrently for load testing
- **Configurable Concurrency**: Control the number of parallel workers
- **Performance Metrics**: Track orders per second and completion times
- **Retry Logic**: Automatic retry for failed orders in parallel execution
- **Error Handling**: Comprehensive error handling and logging
- **Authentication**: Secure login management with token-based authentication

## Load Testing

The tool now supports parallel order creation for load testing:

- **Serial Mode**: Orders are created one after another (default for small counts)
- **Parallel Mode**: Orders are created concurrently using ThreadPoolExecutor
- **Worker Control**: Configure the number of concurrent workers (default: 10)
- **Performance Tracking**: Monitor orders per second and total execution time

### Load Testing Examples

```bash
# Create 100 orders with 10 parallel workers (default)
python3 main.py orders 100 --parallel

# Create 500 orders with 20 parallel workers
python3 main.py orders 500 --parallel --workers 20

# Create 1000 orders with 50 parallel workers (high load)
python3 main.py orders 1000 --parallel --workers 50
```

## Configuration

You can modify the configuration in the respective modules:

- **Login credentials**: Edit `login.py` or use `set_credentials()` method
- **Order parameters**: Edit the config dictionary in `orders.py`
- **Base URL**: Currently hardcoded as `https://testapi.advanzinnovation.com`

## Requirements

- Python 3.6+
- requests library
- Valid SDI API credentials
