#!/usr/bin/env python3
"""
Simplified LangChain-style implementation for SageMaker Llama3 8B endpoint.
Provides conversation with memory without complex LangChain dependencies.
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

class SimpleSageMakerChat:
    """Simple conversation interface with memory for SageMaker."""
    
    def __init__(self, memory_window: int = 10):
        """Initialize the chat with memory."""
        try:
            self.client = boto3.client('sagemaker-runtime', region_name=REGION)
            self.memory_window = memory_window
            self.conversation_history = []
            print(f"✓ Connected to SageMaker endpoint: {ENDPOINT_NAME}")
            print(f"✓ Region: {REGION}")
            print(f"✓ Memory window: {memory_window} messages")
        except Exception as e:
            print(f"❌ Failed to initialize SageMaker client: {e}")
            sys.exit(1)
    
    def invoke_endpoint(self, prompt, max_new_tokens=150, temperature=0.7, top_p=0.9):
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
            # Prepare the request payload
            payload = {
                "inputs": prompt,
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
            if generated_text.startswith(prompt):
                response_text = generated_text[len(prompt):].strip()
            else:
                response_text = generated_text.strip()
            
            return response_text
            
        except NoCredentialsError:
            return "❌ Error: AWS credentials not found. Please configure your AWS credentials."
        except ClientError as e:
            return f"❌ AWS Client Error: {e}"
        except Exception as e:
            return f"❌ Unexpected error: {e}"
    
    def build_context_prompt(self, current_message):
        """Build a prompt that includes conversation history."""
        # Use a professional conversation template
        context = "The following is a friendly conversation between a human and an AI assistant. The assistant is helpful, creative, clever, and very friendly.\n\n"
        
        # Include recent conversation history (limited by memory window)
        recent_history = self.conversation_history[-(self.memory_window * 2):]  # Each exchange is 2 messages
        
        for entry in recent_history:
            if entry['role'] == 'human':
                context += f"Human: {entry['content']}\n"
            else:
                context += f"Assistant: {entry['content']}\n"
        
        context += f"Human: {current_message}\nAssistant:"
        return context
    
    def add_to_memory(self, role, content):
        """Add a message to conversation memory."""
        self.conversation_history.append({
            'role': role,
            'content': content
        })
        
        # Keep memory within window size (each exchange = 2 messages)
        max_messages = self.memory_window * 2
        if len(self.conversation_history) > max_messages:
            self.conversation_history = self.conversation_history[-max_messages:]
    
    def clear_memory(self):
        """Clear conversation memory."""
        self.conversation_history = []
        print("🗑️  Conversation memory cleared.")
    
    def get_memory_summary(self):
        """Get a summary of the conversation memory."""
        if not self.conversation_history:
            return "📝 No conversation history."
        
        summary = f"📝 Conversation Memory ({len(self.conversation_history)} messages):\n"
        summary += "=" * 50 + "\n"
        
        for i, entry in enumerate(self.conversation_history, 1):
            role_icon = "👤" if entry['role'] == 'human' else "🤖"
            summary += f"{i}. {role_icon} {entry['role'].title()}: {entry['content'][:100]}...\n"
        
        return summary
    
    def chat(self, message, **kwargs):
        """Send a message and get a response with memory."""
        try:
            # Build context with conversation history
            context_prompt = self.build_context_prompt(message)
            
            # Get response from SageMaker
            response = self.invoke_endpoint(context_prompt, **kwargs)
            
            # Add to memory if successful
            if not response.startswith("❌"):
                self.add_to_memory('human', message)
                self.add_to_memory('assistant', response)
            
            return response
            
        except Exception as e:
            return f"❌ Error during conversation: {e}"
    
    def start_interactive_chat(self):
        """Start the interactive chat session."""
        print("\n🚀 Simple LangChain-style SageMaker Chat")
        print("=" * 50)
        print("Features:")
        print("  ✓ Conversation memory with sliding window")
        print("  ✓ Professional prompt templating")
        print("  ✓ Lightweight implementation")
        print("\nCommands:")
        print("  /help     - Show this help message")
        print("  /memory   - Show conversation memory")
        print("  /clear    - Clear conversation memory")
        print("  /settings - Show/modify generation settings")
        print("  /quit     - Exit the chat")
        print("=" * 50)
        print("💬 Start chatting! (Type your message and press Enter)\n")
        
        # Default settings
        settings = {
            'max_new_tokens': 150,
            'temperature': 0.7,
            'top_p': 0.9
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
                        print("  /memory   - Show conversation memory")
                        print("  /clear    - Clear conversation memory")
                        print("  /settings - Show/modify generation settings")
                        print("  /quit     - Exit the chat")
                        continue
                    elif user_input == '/memory':
                        print(self.get_memory_summary())
                        continue
                    elif user_input == '/clear':
                        self.clear_memory()
                        continue
                    elif user_input == '/settings':
                        self._handle_settings(settings)
                        continue
                    else:
                        print("❓ Unknown command. Type /help for available commands.")
                        continue
                
                # Get response using memory-enabled chat
                print("🤖 Assistant: ", end="", flush=True)
                response = self.chat(user_input, **settings)
                print(response)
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
        print(f"  Memory window: {self.memory_window}")
        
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
            
            # Memory window
            new_window = input(f"Memory window ({self.memory_window}): ").strip()
            if new_window:
                self.memory_window = int(new_window)
            
            print("✓ Settings updated!")
            
        except ValueError as e:
            print(f"❌ Invalid input: {e}")

def main():
    """Main function to start the simple chat."""
    try:
        chat = SimpleSageMakerChat()
        chat.start_interactive_chat()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
