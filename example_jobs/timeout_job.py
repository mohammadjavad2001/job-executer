#!/usr/bin/env python3
"""
Timeout Job Example
This job runs indefinitely to test timeout handling
Submit with a short timeout (e.g., 10 seconds) to see timeout in action
"""
import time

print("Starting infinite job (will timeout)...")
print("This job will run until timeout is reached")
print("-" * 50)

counter = 0
while True:
    counter += 1
    print(f"Still running... iteration {counter}")
    time.sleep(1)


