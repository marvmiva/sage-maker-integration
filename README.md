# SageMaker Llama3 8B Endpoint Usage Guide

## Endpoint Information
- **Full URL**: https://runtime.sagemaker.eu-north-1.amazonaws.com/endpoints/jumpstart-dft-meta-textgeneration-l-20250819-032627/invocations
- **Endpoint Name**: jumpstart-dft-meta-textgeneration-l-20250819-032627
- **Model**: Llama3 8B Parameter Model
- **Region**: eu-north-1

**Note**: When using boto3 (Python SDK), you only need the **endpoint name** and **region**. The SDK automatically constructs the full URL.

## Prerequisites
- AWS credentials configured (AWS CLI, environment variables, or IAM role)
- Appropriate permissions to invoke SageMaker endpoints
- Python 3.7+ with pip installed
- boto3 and botocore packages (install with `pip install -r requirements.txt`)

## Quick Start

### Option 1: Using Makefile (Recommended)
```bash
make quick-start    # Sets up .env and installs dependencies
# Edit .env with your AWS credentials
make test          # Run quick test
```

### Option 2: Manual Setup
1. **Install dependencies**: `pip3 install -r requirements.txt`
2. **Configure AWS credentials** (choose one):
   - **Recommended**: Copy `.env.example` to `.env` and fill in your credentials:
     ```bash
     cp .env.example .env
     # Edit .env with your AWS credentials
     ```
   - Run `aws configure` if you have AWS CLI
   - Set environment variables:
     ```bash
     export AWS_ACCESS_KEY_ID=your_access_key
     export AWS_SECRET_ACCESS_KEY=your_secret_key
     export AWS_DEFAULT_REGION=eu-north-1
     ```
   - Use IAM roles if running on AWS infrastructure
3. **Test the setup**: `python3 setup.py`
4. **Run a quick test**: `python3 quick_test.py`

## Makefile Commands
```bash
make help          # Show all available commands
make install       # Install dependencies
make env           # Copy .env.example to .env
make setup         # Run setup script
make test          # Run quick test
make run           # Run full example with multiple prompts
make prompt        # Run with custom prompt 
make conversation        # Run with custom prompt (interactive)
make status        # Show current configuration
make clean         # Clean up generated files
```

## Environment Variables (.env file)
The easiest way to configure credentials is using a `.env` file:

1. Copy the example file: `cp .env.example .env`
2. Edit `.env` with your AWS credentials:
   ```
   AWS_ACCESS_KEY_ID=your_access_key_here
   AWS_SECRET_ACCESS_KEY=your_secret_access_key_here
   AWS_DEFAULT_REGION=eu-north-1
   ```
3. The Python scripts will automatically load these credentials

**Note**: Never commit your `.env` file to version control. It's already included in `.gitignore`.

## Authentication Requirements
SageMaker endpoints require AWS Signature Version 4 authentication. You cannot make simple HTTP requests without proper AWS credentials.

## Usage Methods

### 1. Python with boto3 (Recommended)
See `python_example.py` for a complete implementation.

### 2. AWS CLI
```bash
aws sagemaker-runtime invoke-endpoint \
    --endpoint-name jumpstart-dft-meta-textgeneration-l-20250819-032627 \
    --content-type application/json \
    --body '{"inputs": "Hello, how are you?", "parameters": {"max_new_tokens": 100}}' \
    output.json
```

### 3. cURL with AWS Signature (Advanced)
Requires AWS signature calculation - see `curl_example.sh` for implementation.

## Request Format
The endpoint typically expects JSON input with:
- `inputs`: The text prompt
- `parameters`: Generation parameters like max_new_tokens, temperature, etc.

## Response Format
The endpoint returns JSON with the generated text, typically in a format like:
```json
[{"generated_text": "Your generated response here..."}]
