#!/usr/bin/env python3
"""
Error Job Example
This job intentionally fails to demonstrate error handling
"""
import time

print("Starting job that will fail...")
print("Processing for 2 seconds before error...")
time.sleep(2)

print("About to raise an error...")
raise Exception("Intentional error for testing error handling")


