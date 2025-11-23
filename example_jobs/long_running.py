#!/usr/bin/env python3
"""
Long Running Job Example
Simulates a job that takes longer to complete
"""
import time

print("Starting long-running job...")
print("This job will take approximately 30 seconds")
print("-" * 50)

total_steps = 30
for i in range(total_steps):
    progress = ((i + 1) / total_steps) * 100
    print(f"Progress: {progress:.1f}% ({i+1}/{total_steps})")
    time.sleep(1)

print("-" * 50)
print("✓ Long-running job completed!")


