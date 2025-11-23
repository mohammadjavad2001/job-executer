#!/usr/bin/env python3
"""
Simple Hello World job
"""
import time

print("=" * 50)
print("Hello from Distributed Job Execution Platform!")
print("=" * 50)
print("\nStarting job execution...")

for i in range(5):
    print(f"Step {i+1}/5 - Processing...")
    time.sleep(1)

print("\n✓ Job completed successfully!")
print("=" * 50)


