#!/usr/bin/env python3
"""
Interactive chat interface for SageMaker Llama3 8B endpoint.
Provides continuous conversation without terminating after each response.
"""

import boto3
import json
import os
import sys
from botocore.exceptions import ClientError, NoCredentialsError
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Endpoint configuration from environment variables or defaults
ENDPOINT_NAME = os.getenv("SAGEMAKER_ENDPOINT_NAME", "jumpstart-dft-meta-textgeneration-l-20250819-032627")
REGION = os.getenv("SAGEMAKER_REGION", "eu-north-1")

class SageMakerChat:
    def __init__(self):
        """Initialize the SageMaker chat client."""
        try:
            self.client = boto3.client('sagemaker-runtime', region_name=REGION)
            self.conversation_history = []
            print(f"✓ Connected to SageMaker endpoint: {ENDPOINT_NAME}")
            print(f"✓ Region: {REGION}")
        except Exception as e:
            print(f"❌ Failed to initialize SageMaker client: {e}")
            sys.exit(1)
    
    def invoke_endpoint(self, prompt, max_new_tokens=150, temperature=0.7, top_p=0.9, include_history=True):
        """
        Invoke the SageMaker endpoint with the given prompt.
        
        Args:
            prompt (str): The input text prompt
            max_new_tokens (int): Maximum number of tokens to generate
            temperature (float): Controls randomness (0.0 to 1.0)
            top_p (float): Controls diversity via nucleus sampling
            include_history (bool): Whether to include conversation history
        
        Returns:
            str: Generated text response
        """
        try:
            # Build context with conversation history if requested
            if include_history and self.conversation_history:
                context_prompt = self._build_context_prompt(prompt)
            else:
                context_prompt = prompt
            
            # Prepare the request payload
            payload = {
                "inputs": context_prompt,
                "parameters": {
                    "max_new_tokens": max_new_tokens,
                    "temperature": temperature,
                    "top_p": top_p,
                    "do_sample": True,
                    "repetition_penalty": 1.1
                }
            }
            
            # Invoke the endpoint
            response = self.client.invoke_endpoint(
                EndpointName=ENDPOINT_NAME,
                ContentType='application/json',
                Body=json.dumps(payload)
            )
            
            # Parse the response
            result = json.loads(response['Body'].read().decode())
            
            # Extract generated text (format may vary)
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get('generated_text', '')
            elif isinstance(result, dict):
                generated_text = result.get('generated_text', str(result))
            else:
                generated_text = str(result)
            
            # Extract only the new response (remove the input prompt)
            if generated_text.startswith(context_prompt):
                response_text = generated_text[len(context_prompt):].strip()
            else:
                response_text = generated_text.strip()
            
            return response_text
            
        except NoCredentialsError:
            return "❌ Error: AWS credentials not found. Please configure your AWS credentials."
        except ClientError as e:
            return f"❌ AWS Client Error: {e}"
        except Exception as e:
            return f"❌ Unexpected error: {e}"
    
    def _build_context_prompt(self, current_prompt):
        """Build a prompt that includes conversation history."""
        context = ""
        
        # Include last few exchanges for context (limit to avoid token limits)
        recent_history = self.conversation_history[-6:]  # Last 3 exchanges (user + assistant)
        
        for entry in recent_history:
            if entry['role'] == 'user':
                context += f"Human: {entry['content']}\n"
            else:
                context += f"Assistant: {entry['content']}\n"
        
        context += f"Human: {current_prompt}\nAssistant:"
        return context
    
    def add_to_history(self, role, content):
        """Add a message to conversation history."""
        self.conversation_history.append({
            'role': role,
            'content': content
        })
    
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        print("🗑️  Conversation history cleared.")
    
    def show_history(self):
        """Display conversation history."""
        if not self.conversation_history:
            print("📝 No conversation history.")
            return
        
        print("\n📝 Conversation History:")
        print("=" * 50)
        for i, entry in enumerate(self.conversation_history, 1):
            role_icon = "👤" if entry['role'] == 'user' else "🤖"
            print(f"{i}. {role_icon} {entry['role'].title()}: {entry['content'][:100]}...")
        print("=" * 50)
    
    def start_chat(self):
        """Start the interactive chat session."""
        print("\n🚀 SageMaker Llama3 Interactive Chat")
        print("=" * 50)
        print("Commands:")
        print("  /help     - Show this help message")
        print("  /history  - Show conversation history")
        print("  /clear    - Clear conversation history")
        print("  /settings - Show/modify generation settings")
        print("  /quit     - Exit the chat")
        print("=" * 50)
        print("💬 Start chatting! (Type your message and press Enter)\n")
        
        # Default settings
        settings = {
            'max_new_tokens': 150,
            'temperature': 0.7,
            'top_p': 0.9,
            'include_history': True
        }
        
        while True:
            try:
                # Get user input
                user_input = input("👤 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.startswith('/'):
                    if user_input == '/quit':
                        print("👋 Goodbye!")
                        break
                    elif user_input == '/help':
                        print("\n📖 Available Commands:")
                        print("  /help     - Show this help message")
                        print("  /history  - Show conversation history")
                        print("  /clear    - Clear conversation history")
                        print("  /settings - Show/modify generation settings")
                        print("  /quit     - Exit the chat")
                        continue
                    elif user_input == '/history':
                        self.show_history()
                        continue
                    elif user_input == '/clear':
                        self.clear_history()
                        continue
                    elif user_input == '/settings':
                        self._handle_settings(settings)
                        continue
                    else:
                        print("❓ Unknown command. Type /help for available commands.")
                        continue
                
                # Add user message to history
                self.add_to_history('user', user_input)
                
                # Get response from SageMaker
                print("🤖 Assistant: ", end="", flush=True)
                response = self.invoke_endpoint(
                    user_input,
                    max_new_tokens=settings['max_new_tokens'],
                    temperature=settings['temperature'],
                    top_p=settings['top_p'],
                    include_history=settings['include_history']
                )
                
                print(response)
                
                # Add assistant response to history
                if not response.startswith("❌"):
                    self.add_to_history('assistant', response)
                
                print()  # Add blank line for readability
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat interrupted. Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Chat ended. Goodbye!")
                break
    
    def _handle_settings(self, settings):
        """Handle settings modification."""
        print(f"\n⚙️  Current Settings:")
        print(f"  Max tokens: {settings['max_new_tokens']}")
        print(f"  Temperature: {settings['temperature']}")
        print(f"  Top-p: {settings['top_p']}")
        print(f"  Include history: {settings['include_history']}")
        
        try:
            print("\nPress Enter to keep current value, or enter new value:")
            
            # Max tokens
            new_tokens = input(f"Max tokens ({settings['max_new_tokens']}): ").strip()
            if new_tokens:
                settings['max_new_tokens'] = int(new_tokens)
            
            # Temperature
            new_temp = input(f"Temperature ({settings['temperature']}): ").strip()
            if new_temp:
                settings['temperature'] = float(new_temp)
            
            # Top-p
            new_top_p = input(f"Top-p ({settings['top_p']}): ").strip()
            if new_top_p:
                settings['top_p'] = float(new_top_p)
            
            # Include history
            new_history = input(f"Include history ({settings['include_history']}) [y/n]: ").strip().lower()
            if new_history in ['y', 'yes', 'true']:
                settings['include_history'] = True
            elif new_history in ['n', 'no', 'false']:
                settings['include_history'] = False
            
            print("✓ Settings updated!")
            
        except ValueError as e:
            print(f"❌ Invalid input: {e}")

def main():
    """Main function to start the interactive chat."""
    chat = SageMakerChat()
    chat.start_chat()

if __name__ == "__main__":
    main()
