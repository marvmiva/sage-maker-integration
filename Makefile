# SageMaker Llama3 8B Endpoint Makefile

# Variables
PYTHON := python3
PIP := pip3
VENV := venv
REQUIREMENTS := requirements.txt

# Default target
.PHONY: help
help:
	@echo "SageMaker Endpoint Management"
	@echo "============================="
	@echo ""
	@echo "Available commands:"
	@echo "  make install     - Install dependencies"
	@echo "  make setup       - Run setup script to check configuration"
	@echo "  make test        - Run quick test"
	@echo "  make run         - Run full example with multiple prompts"
	@echo "  make chat        - Start interactive chat (continuous)"
	@echo "  make conversation- Start LangChain conversation (with memory)"
	@echo "  make prompt      - Run with custom prompt (single response)"
	@echo "  make clean       - Clean up generated files"
	@echo "  make venv        - Create virtual environment"
	@echo "  make venv-install- Install in virtual environment"
	@echo "  make env         - Copy .env.example to .env"
	@echo ""
	@echo "Quick start:"
	@echo "  1. make env      (copy .env.example to .env and edit it)"
	@echo "  2. make install  (install dependencies)"
	@echo "  3. make setup    (verify configuration)"
	@echo "  4. make test     (run quick test)"

# Install dependencies
.PHONY: install
install:
	@echo "Installing dependencies..."
	$(PIP) install -r $(REQUIREMENTS)
	@echo "✓ Dependencies installed successfully"

# Create virtual environment
.PHONY: venv
venv:
	@echo "Creating virtual environment..."
	$(PYTHON) -m venv $(VENV)
	@echo "✓ Virtual environment created"
	@echo "To activate: source $(VENV)/bin/activate"

# Install in virtual environment
.PHONY: venv-install
venv-install: venv
	@echo "Installing dependencies in virtual environment..."
	$(VENV)/bin/pip install -r $(REQUIREMENTS)
	@echo "✓ Dependencies installed in virtual environment"

# Copy .env.example to .env
.PHONY: env
env:
	@if [ ! -f .env ]; then \
		echo "Copying .env.example to .env..."; \
		cp .env.example .env; \
		echo "✓ .env file created"; \
		echo "⚠️  Please edit .env with your AWS credentials"; \
	else \
		echo "✓ .env file already exists"; \
	fi

# Run setup script
.PHONY: setup
setup:
	@echo "Running setup and configuration check..."
	$(PYTHON) setup.py

# Run quick test
.PHONY: test
test:
	@echo "Running quick test..."
	$(PYTHON) quick_test.py

# Run full example
.PHONY: run
run:
	@echo "Running full example with multiple test prompts..."
	$(PYTHON) python_example.py

# Run interactive chat (continuous conversation)
.PHONY: chat
chat:
	@echo "Starting interactive chat..."
	$(PYTHON) chat_interactive.py

# Run LangChain conversation (with memory)
.PHONY: conversation
conversation:
	@echo "Starting LangChain-style conversation..."
	$(PYTHON) langchain_simple.py

# Run with custom prompt (single response)
.PHONY: prompt
prompt:
	@read -p "Enter your prompt: " prompt; \
	echo "Running with custom prompt: $$prompt"; \
	$(PYTHON) python_example.py "$$prompt"

# Test cURL example
.PHONY: curl-test
curl-test:
	@echo "Testing cURL example..."
	./curl_example.sh test

# Run cURL demo
.PHONY: curl-demo
curl-demo:
	@echo "Running cURL demo..."
	./curl_example.sh demo

# Clean up generated files
.PHONY: clean
clean:
	@echo "Cleaning up generated files..."
	rm -f response.json output.json quick_test.py
	rm -rf __pycache__/
	rm -rf *.pyc
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +
	@echo "✓ Cleanup completed"

# Clean everything including virtual environment
.PHONY: clean-all
clean-all: clean
	@echo "Removing virtual environment..."
	rm -rf $(VENV)
	@echo "✓ Full cleanup completed"

# Check if .env exists
.PHONY: check-env
check-env:
	@if [ ! -f .env ]; then \
		echo "❌ .env file not found"; \
		echo "Run 'make env' to create it from .env.example"; \
		exit 1; \
	else \
		echo "✓ .env file exists"; \
	fi

# Full setup workflow
.PHONY: init
init: env install setup
	@echo ""
	@echo "🎉 Initial setup completed!"
	@echo "Next steps:"
	@echo "  1. Edit .env with your AWS credentials"
	@echo "  2. Run 'make test' to verify everything works"

# Development workflow
.PHONY: dev
dev: check-env install setup test
	@echo ""
	@echo "🚀 Development environment ready!"
	@echo "Run 'make run' to test with multiple prompts"

# Show current configuration
.PHONY: status
status:
	@echo "Current Configuration:"
	@echo "====================="
	@echo "Python: $(shell $(PYTHON) --version)"
	@echo "Pip: $(shell $(PIP) --version)"
	@if [ -f .env ]; then \
		echo "✓ .env file exists"; \
		echo "Endpoint: $(shell grep SAGEMAKER_ENDPOINT_NAME .env | cut -d'=' -f2)"; \
		echo "Region: $(shell grep SAGEMAKER_REGION .env | cut -d'=' -f2)"; \
	else \
		echo "❌ .env file missing"; \
	fi
	@if [ -d $(VENV) ]; then \
		echo "✓ Virtual environment exists"; \
	else \
		echo "❌ Virtual environment not found"; \
	fi

# Install and run in one command
.PHONY: quick-start
quick-start:
	@echo "🚀 Quick start setup..."
	@make env
	@make install
	@echo ""
	@echo "⚠️  Please edit .env with your AWS credentials, then run:"
	@echo "   make test"
