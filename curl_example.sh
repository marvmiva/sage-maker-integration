#!/bin/bash
"""
cURL example for SageMaker endpoint with AWS Signature V4
This is an advanced example showing how to use cURL with proper AWS authentication.
Note: This requires aws-cli to be installed and configured.
"""

# Endpoint configuration
ENDPOINT_NAME="jumpstart-dft-meta-textgeneration-l-20250819-032627"
REGION="eu-north-1"
SERVICE="sagemaker"
HOST="runtime.sagemaker.${REGION}.amazonaws.com"
URL="https://${HOST}/endpoints/${ENDPOINT_NAME}/invocations"

# Function to make authenticated request using AWS CLI
make_request_with_awscli() {
    local prompt="$1"
    local max_tokens="${2:-100}"
    
    echo "Making request with AWS CLI..."
    echo "Prompt: $prompt"
    echo "Max tokens: $max_tokens"
    echo "----------------------------------------"
    
    # Create temporary file for request body
    local temp_file=$(mktemp)
    cat > "$temp_file" << EOF
{
    "inputs": "$prompt",
    "parameters": {
        "max_new_tokens": $max_tokens,
        "temperature": 0.7,
        "top_p": 0.9,
        "do_sample": true
    }
}
EOF
    
    # Use AWS CLI to invoke endpoint
    aws sagemaker-runtime invoke-endpoint \
        --region "$REGION" \
        --endpoint-name "$ENDPOINT_NAME" \
        --content-type "application/json" \
        --body "file://$temp_file" \
        response.json
    
    # Check if request was successful
    if [ $? -eq 0 ]; then
        echo "Response received:"
        cat response.json | python3 -m json.tool
    else
        echo "Request failed!"
    fi
    
    # Clean up
    rm -f "$temp_file"
}

# Function to demonstrate manual signature calculation (advanced)
make_request_with_manual_signature() {
    echo "Manual signature calculation is complex and requires:"
    echo "1. AWS Access Key ID and Secret Access Key"
    echo "2. Proper timestamp formatting"
    echo "3. Canonical request creation"
    echo "4. String-to-sign creation"
    echo "5. Signature calculation using HMAC-SHA256"
    echo ""
    echo "For production use, it's recommended to use:"
    echo "- AWS CLI (as shown above)"
    echo "- AWS SDKs (boto3 for Python)"
    echo "- AWS IAM roles when running on AWS infrastructure"
    echo ""
    echo "If you need manual signature calculation, refer to:"
    echo "https://docs.aws.amazon.com/general/latest/gr/sigv4_signing.html"
}

# Function to test endpoint connectivity (without authentication)
test_connectivity() {
    echo "Testing basic connectivity to endpoint..."
    echo "Note: This will fail with authentication error, but confirms the endpoint is reachable"
    echo "----------------------------------------"
    
    curl -v -X POST "$URL" \
        -H "Content-Type: application/json" \
        -d '{"inputs": "test", "parameters": {"max_new_tokens": 10}}' \
        2>&1 | head -20
}

# Main function
main() {
    echo "SageMaker Endpoint cURL Examples"
    echo "================================"
    
    # Check if AWS CLI is available
    if ! command -v aws &> /dev/null; then
        echo "AWS CLI not found. Please install it first:"
        echo "https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
        exit 1
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        echo "AWS credentials not configured. Please run 'aws configure' first."
        exit 1
    fi
    
    echo "AWS CLI found and credentials configured."
    echo ""
    
    # Parse command line arguments
    case "${1:-demo}" in
        "demo")
            echo "Running demo with sample prompts..."
            make_request_with_awscli "Hello, how are you?" 50
            echo ""
            make_request_with_awscli "Explain machine learning in one sentence:" 30
            ;;
        "test")
            test_connectivity
            ;;
        "manual")
            make_request_with_manual_signature
            ;;
        *)
            echo "Usage: $0 [demo|test|manual|\"your custom prompt\"]"
            echo ""
            echo "Examples:"
            echo "  $0 demo                    # Run demo with sample prompts"
            echo "  $0 test                    # Test basic connectivity"
            echo "  $0 manual                  # Show manual signature info"
            echo "  $0 \"What is AI?\"           # Custom prompt"
            ;;
    esac
    
    # If argument looks like a custom prompt
    if [[ "$1" != "demo" && "$1" != "test" && "$1" != "manual" && -n "$1" ]]; then
        make_request_with_awscli "$1" 100
    fi
}

# Run main function with all arguments
main "$@"
