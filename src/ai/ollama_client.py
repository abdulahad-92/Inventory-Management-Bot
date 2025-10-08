"""
Ollama Client Module

This module handles integration with Ollama for local LLM inference.
It provides a client for communicating with Ollama API and managing models.
"""

from typing import Dict, List, Optional, Any, Union
import logging
import requests
import json
import time
from datetime import datetime
from dataclasses import dataclass
import asyncio
import aiohttp

logger = logging.getLogger(__name__)

@dataclass
class OllamaModel:
    """Ollama model information."""
    name: str
    size: int
    digest: str
    modified_at: str
    family: str = ""

@dataclass
class OllamaResponse:
    """Response from Ollama API."""
    response: str
    model: str
    created_at: str
    done: bool
    total_duration: int
    load_duration: int
    prompt_eval_count: int
    prompt_eval_duration: int
    eval_count: int
    eval_duration: int

class OllamaClient:
    """
    Client for interacting with Ollama API.
    
    Handles model management, text generation, and streaming responses
    from local Ollama instances.
    """
    
    def __init__(self, base_url: str = "http://localhost:11434", 
                 default_model: str = "tinyllama",
                 timeout: int = 30):
        """
        Initialize the Ollama client.
        
        Args:
            base_url: Base URL for Ollama API
            default_model: Default model to use
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.default_model = default_model
        self.timeout = timeout
        self.session = requests.Session()
        self.session.timeout = timeout
        
        # Model cache
        self.available_models: List[OllamaModel] = []
        self.model_last_checked = None
        
        # Performance tracking
        self.request_count = 0
        self.total_tokens = 0
        self.total_duration = 0
    
    def is_available(self) -> bool:
        """
        Check if Ollama is available and running.
        
        Returns:
            True if Ollama is available, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Ollama not available: {e}")
            return False
    
    def get_available_models(self, force_refresh: bool = False) -> List[OllamaModel]:
        """
        Get list of available models.
        
        Args:
            force_refresh: Force refresh of model list
            
        Returns:
            List of available models
        """
        try:
            # Check if we need to refresh
            if (not force_refresh and 
                self.available_models and 
                self.model_last_checked and 
                (datetime.now() - self.model_last_checked).seconds < 300):  # 5 minutes cache
                return self.available_models
            
            response = self.session.get(f"{self.base_url}/api/tags")
            response.raise_for_status()
            
            data = response.json()
            models = []
            
            for model_data in data.get('models', []):
                model = OllamaModel(
                    name=model_data.get('name', ''),
                    size=model_data.get('size', 0),
                    digest=model_data.get('digest', ''),
                    modified_at=model_data.get('modified_at', ''),
                    family=model_data.get('details', {}).get('family', '')
                )
                models.append(model)
            
            self.available_models = models
            self.model_last_checked = datetime.now()
            
            logger.info(f"Found {len(models)} available models")
            return models
            
        except Exception as e:
            logger.error(f"Error getting available models: {e}")
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """
        Pull a model from Ollama registry.
        
        Args:
            model_name: Name of the model to pull
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Pulling model: {model_name}")
            
            response = self.session.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                stream=True
            )
            response.raise_for_status()
            
            # Process streaming response
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        if 'status' in data:
                            logger.info(f"Pull status: {data['status']}")
                        if data.get('status') == 'success':
                            logger.info(f"Model pulled successfully: {model_name}")
                            return True
                    except json.JSONDecodeError:
                        continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error pulling model {model_name}: {e}")
            return False
    
    def generate_text(self, prompt: str, model: str = None, 
                     stream: bool = False, **kwargs) -> Union[str, OllamaResponse]:
        """
        Generate text using Ollama.
        
        Args:
            prompt: Input prompt
            model: Model to use (defaults to default_model)
            stream: Whether to stream the response
            **kwargs: Additional parameters for generation
            
        Returns:
            Generated text or OllamaResponse object
        """
        try:
            if model is None:
                model = self.default_model
            
            # Check if model is available
            if not self._is_model_available(model):
                logger.error(f"Model not available: {model}")
                return "Error: Model not available. Please ensure the model is installed."
            
            # Prepare request data
            request_data = {
                "model": model,
                "prompt": prompt,
                "stream": stream,
                **kwargs
            }
            
            start_time = time.time()
            
            if stream:
                return self._generate_streaming(request_data)
            else:
                return self._generate_non_streaming(request_data, start_time)
                
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return f"Error generating text: {str(e)}"
    
    def _generate_non_streaming(self, request_data: Dict[str, Any], start_time: float) -> str:
        """Generate text without streaming."""
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=request_data
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Update performance tracking
            self.request_count += 1
            self.total_tokens += data.get('eval_count', 0)
            self.total_duration += int((time.time() - start_time) * 1000)
            
            return data.get('response', '')
            
        except Exception as e:
            logger.error(f"Error in non-streaming generation: {e}")
            return f"Error: {str(e)}"
    
    def _generate_streaming(self, request_data: Dict[str, Any]) -> str:
        """Generate text with streaming."""
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json=request_data,
                stream=True
            )
            response.raise_for_status()
            
            full_response = ""
            
            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line.decode('utf-8'))
                        if 'response' in data:
                            full_response += data['response']
                        
                        if data.get('done', False):
                            break
                    except json.JSONDecodeError:
                        continue
            
            return full_response
            
        except Exception as e:
            logger.error(f"Error in streaming generation: {e}")
            return f"Error: {str(e)}"
    
    def chat_completion(self, messages: List[Dict[str, str]], 
                       model: str = None, **kwargs) -> str:
        """
        Generate chat completion using conversation format.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use
            **kwargs: Additional parameters
            
        Returns:
            Generated response
        """
        try:
            if model is None:
                model = self.default_model
            
            # Convert messages to prompt format
            prompt = self._messages_to_prompt(messages)
            
            return self.generate_text(prompt, model, **kwargs)
            
        except Exception as e:
            logger.error(f"Error in chat completion: {e}")
            return f"Error: {str(e)}"
    
    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert chat messages to prompt format."""
        prompt_parts = []
        
        for message in messages:
            role = message.get('role', 'user')
            content = message.get('content', '')
            
            if role == 'system':
                prompt_parts.append(f"System: {content}")
            elif role == 'user':
                prompt_parts.append(f"Human: {content}")
            elif role == 'assistant':
                prompt_parts.append(f"Assistant: {content}")
        
        prompt_parts.append("Assistant:")
        return "\n".join(prompt_parts)
    
    def _is_model_available(self, model_name: str) -> bool:
        """Check if a model is available."""
        models = self.get_available_models()
        return any(model.name == model_name for model in models)
    
    def get_model_info(self, model_name: str) -> Optional[Dict[str, Any]]:
        """
        Get information about a specific model.
        
        Args:
            model_name: Name of the model
            
        Returns:
            Model information dictionary or None
        """
        try:
            response = self.session.post(
                f"{self.base_url}/api/show",
                json={"name": model_name}
            )
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error getting model info for {model_name}: {e}")
            return None
    
    def delete_model(self, model_name: str) -> bool:
        """
        Delete a model from Ollama.
        
        Args:
            model_name: Name of the model to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = self.session.delete(
                f"{self.base_url}/api/delete",
                json={"name": model_name}
            )
            response.raise_for_status()
            
            logger.info(f"Model deleted successfully: {model_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting model {model_name}: {e}")
            return False
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        return {
            "request_count": self.request_count,
            "total_tokens": self.total_tokens,
            "total_duration_ms": self.total_duration,
            "average_tokens_per_request": self.total_tokens / max(self.request_count, 1),
            "average_duration_ms": self.total_duration / max(self.request_count, 1),
            "base_url": self.base_url,
            "default_model": self.default_model,
            "available_models": len(self.available_models)
        }
    
    def reset_stats(self):
        """Reset performance statistics."""
        self.request_count = 0
        self.total_tokens = 0
        self.total_duration = 0
        logger.info("Performance statistics reset")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check on the Ollama service.
        
        Returns:
            Health check results
        """
        try:
            start_time = time.time()
            
            # Check if service is available
            is_available = self.is_available()
            
            # Get model list
            models = self.get_available_models() if is_available else []
            
            # Test generation if available
            test_success = False
            if is_available and models:
                try:
                    test_response = self.generate_text("Hello", max_tokens=10)
                    test_success = "Hello" in test_response or "error" not in test_response.lower()
                except:
                    test_success = False
            
            response_time = int((time.time() - start_time) * 1000)
            
            return {
                "available": is_available,
                "response_time_ms": response_time,
                "models_count": len(models),
                "test_generation_success": test_success,
                "default_model_available": self._is_model_available(self.default_model),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in health check: {e}")
            return {
                "available": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def set_default_model(self, model_name: str) -> bool:
        """
        Set the default model.
        
        Args:
            model_name: Name of the model to set as default
            
        Returns:
            True if successful, False otherwise
        """
        if self._is_model_available(model_name):
            self.default_model = model_name
            logger.info(f"Default model set to: {model_name}")
            return True
        else:
            logger.error(f"Model not available: {model_name}")
            return False
    
    def close(self):
        """Close the client and cleanup resources."""
        if hasattr(self, 'session'):
            self.session.close()
        logger.info("Ollama client closed")
