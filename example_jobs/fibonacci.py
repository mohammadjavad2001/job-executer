#!/usr/bin/env python3
"""
Fibonacci Calculation Job
Calculates and displays Fibonacci sequence
"""

def fibonacci(n):
    """Generate Fibonacci sequence up to n terms"""
    fib_sequence = []
    a, b = 0, 1
    for _ in range(n):
        fib_sequence.append(a)
        a, b = b, a + b
    return fib_sequence

print("Fibonacci Sequence Calculator")
print("=" * 50)

n_terms = 20
print(f"Calculating first {n_terms} Fibonacci numbers...")

result = fibonacci(n_terms)

print("\nResults:")
for i, num in enumerate(result, 1):
    print(f"F({i}) = {num}")

print("\n" + "=" * 50)
print(f"✓ Successfully calculated {n_terms} Fibonacci numbers!")


