#!/usr/bin/env python3
"""
LangChain implementation for SageMaker Llama3 8B endpoint.
Provides conversation with memory and advanced features using LangChain.
"""

import boto3
import json
import os
import sys
from typing import Any, Dict, List, Optional
from botocore.exceptions import ClientError, NoCredentialsError
from dotenv import load_dotenv

try:
    from langchain_core.language_models.llms import LLM
    from langchain.memory import ConversationBufferWindowMemory
    from langchain.chains.conversation.base import ConversationChain
    from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
    from langchain_core.callbacks.manager import CallbackManagerForLLMRun
    from langchain_core.prompts import PromptTemplate
except ImportError:
    try:
        # Fallback to older LangChain structure
        from langchain.llms.base import LLM
        from langchain.memory import ConversationBufferWindowMemory
        from langchain.chains import ConversationChain
        from langchain.schema import BaseMessage, HumanMessage, AIMessage
        from langchain.callbacks.manager import CallbackManagerForLLMRun
        from langchain.prompts import PromptTemplate
    except ImportError:
        print("❌ LangChain not installed. Please install with:")
        print("   pip install langchain langchain-community")
        sys.exit(1)

# Load environment variables from .env file
load_dotenv()

# Endpoint configuration from environment variables or defaults
ENDPOINT_NAME = os.getenv("SAGEMAKER_ENDPOINT_NAME", "jumpstart-dft-meta-textgeneration-l-20250819-032627")
REGION = os.getenv("SAGEMAKER_REGION", "eu-north-1")

class SageMakerLLM(LLM):
    """Custom LangChain LLM wrapper for SageMaker endpoints."""
    
    endpoint_name: str = ENDPOINT_NAME
    region_name: str = REGION
    max_new_tokens: int = 150
    temperature: float = 0.7
    top_p: float = 0.9
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        try:
            # Initialize the boto3 client as a regular attribute
            object.__setattr__(self, 'client', boto3.client('sagemaker-runtime', region_name=self.region_name))
            print(f"✓ Connected to SageMaker endpoint: {self.endpoint_name}")
            print(f"✓ Region: {self.region_name}")
        except Exception as e:
            print(f"❌ Failed to initialize SageMaker client: {e}")
            raise
    
    @property
    def _llm_type(self) -> str:
        return "sagemaker-llama3"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """Call the SageMaker endpoint with the given prompt."""
        try:
            # Prepare the request payload
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": kwargs.get("max_new_tokens", self.max_new_tokens),
                    "temperature": kwargs.get("temperature", self.temperature),
                    "top_p": kwargs.get("top_p", self.top_p),
                    "do_sample": True,
                    "repetition_penalty": 1.1
                }
            }
            
            # Add stop sequences if provided
            if stop:
                payload["parameters"]["stop"] = stop
            
            # Invoke the endpoint
            response = self.client.invoke_endpoint(
                EndpointName=self.endpoint_name,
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

class LangChainSageMakerChat:
    """LangChain-powered chat interface for SageMaker."""
    
    def __init__(self, memory_window: int = 10):
        """Initialize the LangChain chat with memory."""
        try:
            # Initialize the custom LLM
            self.llm = SageMakerLLM()
            
            # Initialize memory with a sliding window
            self.memory = ConversationBufferWindowMemory(
                k=memory_window,
                return_messages=True
            )
            
            # Create a custom prompt template
            self.prompt_template = PromptTemplate(
                input_variables=["history", "input"],
                template="""The following is a friendly conversation between a human and an AI assistant. The assistant is helpful, creative, clever, and very friendly.

{history}
Human: {input}
Assistant:"""
            )
            
            # Create the conversation chain
            self.conversation = ConversationChain(
                llm=self.llm,
                memory=self.memory,
                prompt=self.prompt_template,
                verbose=False
            )
            
            print("✓ LangChain conversation chain initialized")
            
        except Exception as e:
            print(f"❌ Failed to initialize LangChain chat: {e}")
            sys.exit(1)
    
    def chat(self, message: str, **kwargs) -> str:
        """Send a message and get a response."""
        try:
            # Update LLM parameters if provided
            if kwargs:
                for key, value in kwargs.items():
                    if hasattr(self.llm, key):
                        setattr(self.llm, key, value)
            
            # Get response from the conversation chain
            response = self.conversation.predict(input=message)
            return response.strip()
            
        except Exception as e:
            return f"❌ Error during conversation: {e}"
    
    def clear_memory(self):
        """Clear conversation memory."""
        self.memory.clear()
        print("🗑️  Conversation memory cleared.")
    
    def get_memory_summary(self):
        """Get a summary of the conversation memory."""
        messages = self.memory.chat_memory.messages
        if not messages:
            return "📝 No conversation history."
        
        summary = f"📝 Conversation Memory ({len(messages)} messages):\n"
        summary += "=" * 50 + "\n"
        
        for i, message in enumerate(messages, 1):
            if isinstance(message, HumanMessage):
                summary += f"{i}. 👤 Human: {message.content[:100]}...\n"
            elif isinstance(message, AIMessage):
                summary += f"{i}. 🤖 Assistant: {message.content[:100]}...\n"
        
        return summary
    
    def start_interactive_chat(self):
        """Start the interactive chat session."""
        print("\n🚀 LangChain SageMaker Llama3 Interactive Chat")
        print("=" * 50)
        print("Features:")
        print("  ✓ Conversation memory with sliding window")
        print("  ✓ Advanced prompt templating")
        print("  ✓ LangChain integration")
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
                
                # Get response using LangChain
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
        print(f"  Memory window: {self.memory.k}")
        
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
            new_window = input(f"Memory window ({self.memory.k}): ").strip()
            if new_window:
                self.memory.k = int(new_window)
            
            print("✓ Settings updated!")
            
        except ValueError as e:
            print(f"❌ Invalid input: {e}")

def main():
    """Main function to start the LangChain chat."""
    try:
        chat = LangChainSageMakerChat()
        chat.start_interactive_chat()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
