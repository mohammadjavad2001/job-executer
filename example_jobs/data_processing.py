#!/usr/bin/env python3
"""
Data Processing Job Example
Simulates processing a dataset and calculating statistics
"""
import random
import time
import json

print("Starting data processing job...")
print("-" * 50)

# Generate random data
data_size = 1000
print(f"Generating {data_size} data points...")
data = [random.randint(1, 100) for _ in range(data_size)]

# Simulate processing delay
print("Processing data...")
time.sleep(2)

# Calculate statistics
result = {
    "count": len(data),
    "sum": sum(data),
    "average": sum(data) / len(data),
    "min": min(data),
    "max": max(data),
    "median": sorted(data)[len(data) // 2]
}

print("\n" + "=" * 50)
print("PROCESSING RESULTS")
print("=" * 50)
print(json.dumps(result, indent=2))
print("=" * 50)
print("\n✓ Data processing completed successfully!")


