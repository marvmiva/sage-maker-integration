#!/usr/bin/env python3
"""
Setup script for SageMaker endpoint testing environment.
This script helps you set up the necessary dependencies and AWS configuration.
"""

import subprocess
import sys
import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
if os.path.exists('.env'):
    load_dotenv()

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed successfully")
        if result.stdout:
            print(f"Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed")
        print(f"Error: {e.stderr.strip()}")
        return False

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("✗ Python 3.7 or higher is required")
        return False
    print(f"✓ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_dependencies():
    """Install required Python packages."""
    packages = ["boto3", "botocore"]
    
    for package in packages:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            return False
    return True

def check_aws_credentials():
    """Check if AWS credentials are configured."""
    print("\nChecking AWS credentials...")
    
    # Check for .env file
    env_file_exists = os.path.exists('.env')
    
    # Check for AWS CLI configuration
    aws_config_path = os.path.expanduser("~/.aws/credentials")
    aws_config_exists = os.path.exists(aws_config_path)
    
    # Check for environment variables
    env_vars = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"]
    env_configured = all(os.getenv(var) for var in env_vars)
    
    if env_file_exists and env_configured:
        print("✓ AWS credentials found in .env file")
        return True
    elif aws_config_exists:
        print("✓ AWS credentials file found at ~/.aws/credentials")
        return True
    elif env_configured:
        print("✓ AWS credentials found in environment variables")
        return True
    else:
        print("✗ AWS credentials not found")
        print("\nTo configure AWS credentials, you can:")
        print("1. Copy .env.example to .env and fill in your credentials")
        print("2. Run 'aws configure' (if AWS CLI is installed)")
        print("3. Set environment variables:")
        print("   export AWS_ACCESS_KEY_ID=your_access_key")
        print("   export AWS_SECRET_ACCESS_KEY=your_secret_key")
        print("   export AWS_DEFAULT_REGION=eu-north-1")
        print("4. Use IAM roles (if running on EC2)")
        return False

def test_boto3_import():
    """Test if boto3 can be imported and basic functionality works."""
    print("\nTesting boto3 import...")
    try:
        import boto3
        client = boto3.client('sts', region_name='eu-north-1')
        print("✓ boto3 imported successfully")
        
        # Try to get caller identity (this will fail if credentials are wrong)
        try:
            identity = client.get_caller_identity()
            print(f"✓ AWS credentials are valid (Account: {identity.get('Account', 'Unknown')})")
            return True
        except Exception as e:
            print(f"✗ AWS credentials test failed: {e}")
            return False
            
    except ImportError as e:
        print(f"✗ Failed to import boto3: {e}")
        return False

def create_test_script():
    """Create a simple test script."""
    test_content = '''#!/usr/bin/env python3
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
'''
    
    try:
        with open("quick_test.py", "w") as f:
            f.write(test_content)
        print("✓ Created quick_test.py")
        return True
    except Exception as e:
        print(f"✗ Failed to create quick_test.py: {e}")
        return False

def main():
    """Main setup function."""
    print("SageMaker Endpoint Setup")
    print("=" * 30)
    
    success = True
    
    # Check Python version
    if not check_python_version():
        success = False
    
    # Install dependencies
    if not install_dependencies():
        success = False
    
    # Check AWS credentials
    if not check_aws_credentials():
        success = False
    
    # Test boto3
    if not test_boto3_import():
        success = False
    
    # Create test script
    if not create_test_script():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("✓ Setup completed successfully!")
        print("\nNext steps:")
        print("1. Run 'python python_example.py' to test the endpoint")
        print("2. Run 'python quick_test.py' for a quick test")
        print("3. Check README.md for more usage examples")
    else:
        print("✗ Setup completed with errors")
        print("Please resolve the issues above before proceeding")

if __name__ == "__main__":
    main()
