#!/usr/bin/env python3
"""
Quick test script for the SageMaker endpoint.
"""

from python_example import invoke_endpoint

def quick_test():
    prompt = "Hello, can you introduce yourself?"
    print(f"Testing with prompt: {prompt}")
    print("=" * 50)
    
    response = invoke_endpoint(prompt, max_new_tokens=50)
    print(f"Response: {response}")

if __name__ == "__main__":
    quick_test()
