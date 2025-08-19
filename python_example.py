#!/usr/bin/env python3
"""
SageMaker Llama3 8B Endpoint Usage Example

This script demonstrates how to invoke a SageMaker endpoint for text generation
using the Llama3 8B parameter model.
"""

import boto3
import json
import os
from botocore.exceptions import ClientError, NoCredentialsError
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Endpoint configuration from environment variables or defaults
ENDPOINT_NAME = os.getenv("SAGEMAKER_ENDPOINT_NAME", "jumpstart-dft-meta-textgeneration-l-20250819-032627")
REGION = os.getenv("SAGEMAKER_REGION", "eu-north-1")

def invoke_endpoint(prompt, max_new_tokens=100, temperature=0.7, top_p=0.9):
    """
    Invoke the SageMaker endpoint with the given prompt.
    
    Args:
        prompt (str): The input text prompt
        max_new_tokens (int): Maximum number of tokens to generate
        temperature (float): Controls randomness (0.0 to 1.0)
        top_p (float): Controls diversity via nucleus sampling
    
    Returns:
        str: Generated text response
    """
    try:
        # Create SageMaker runtime client
        client = boto3.client('sagemaker-runtime', region_name=REGION)
        
        # Prepare the request payload
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": max_new_tokens,
                "temperature": temperature,
                "top_p": top_p,
                "do_sample": True
            }
        }
        
        # Invoke the endpoint
        response = client.invoke_endpoint(
            EndpointName=ENDPOINT_NAME,
            ContentType='application/json',
            Body=json.dumps(payload)
        )
        
        # Parse the response
        result = json.loads(response['Body'].read().decode())
        
        # Extract generated text (format may vary)
        if isinstance(result, list) and len(result) > 0:
            return result[0].get('generated_text', '')
        elif isinstance(result, dict):
            return result.get('generated_text', str(result))
        else:
            return str(result)
            
    except NoCredentialsError:
        return "Error: AWS credentials not found. Please configure your AWS credentials."
    except ClientError as e:
        return f"AWS Client Error: {e}"
    except Exception as e:
        return f"Unexpected error: {e}"

def main():
    """Main function to demonstrate endpoint usage."""
    print("SageMaker Llama3 8B Endpoint Test")
    print("=" * 40)
    
    # Test prompts
    test_prompts = [
        "Hello, how are you today?",
        "Explain quantum computing in simple terms:",
        "Write a short story about a robot:",
        "What are the benefits of renewable energy?"
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\nTest {i}: {prompt}")
        print("-" * 50)
        
        response = invoke_endpoint(
            prompt=prompt,
            max_new_tokens=150,
            temperature=0.7,
            top_p=0.9
        )
        
        print(f"Response: {response}")
        print()

if __name__ == "__main__":
    # You can also run individual tests
    if len(__import__('sys').argv) > 1:
        custom_prompt = " ".join(__import__('sys').argv[1:])
        print(f"Custom prompt: {custom_prompt}")
        response = invoke_endpoint(custom_prompt)
        print(f"Response: {response}")
    else:
        main()
