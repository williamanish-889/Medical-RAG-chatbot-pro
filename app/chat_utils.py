from euriai.langchain import create_chat_model
import os
import time
import hashlib

MODEL = os.getenv("EURI_MODEL", "gpt-4.1-nano")
TEMPERATURE = float(os.getenv("EURI_TEMPERATURE", "0.7"))

# Rate limiting configuration
MAX_RETRIES = 3
INITIAL_RETRY_DELAY = 2  # seconds
MAX_RETRY_DELAY = 60  # seconds
REQUEST_CACHE = {}  # Cache for responses

def get_chat_model(api_key: str):
    """Initialize and return the chat model with error handling."""
    if not api_key:
        raise ValueError("API key is required to initialize the chat model")
    
    try:
        model = create_chat_model(
            api_key=api_key,
            model=MODEL,
            temperature=TEMPERATURE
        )
        return model
    except Exception as e:
        raise RuntimeError(f"Failed to initialize chat model: {str(e)}")

def _get_cache_key(prompt: str) -> str:
    """Generate a cache key for a prompt."""
    return hashlib.md5(prompt.encode()).hexdigest()

def ask_chat_model(chat_model, prompt: str, use_cache: bool = True):
    """Send a prompt to the chat model with retry logic and rate limiting."""
    if not chat_model:
        raise ValueError("Chat model is not initialized")
    if not prompt:
        raise ValueError("Prompt cannot be empty")
    
    # Check cache first
    cache_key = _get_cache_key(prompt)
    if use_cache and cache_key in REQUEST_CACHE:
        return REQUEST_CACHE[cache_key]
    
    # Retry logic with exponential backoff
    retry_delay = INITIAL_RETRY_DELAY
    last_error = None
    
    for attempt in range(MAX_RETRIES):
        try:
            response = chat_model.invoke(prompt)
            result = response.content
            
            # Cache the result
            REQUEST_CACHE[cache_key] = result
            return result
            
        except Exception as e:
            error_str = str(e)
            last_error = e
            
            # Check if it's a rate limit error (429)
            if "429" in error_str or "Too Many Requests" in error_str:
                if attempt < MAX_RETRIES - 1:
                    print(f"⚠️ Rate limited (429). Retrying in {retry_delay} seconds... (Attempt {attempt + 1}/{MAX_RETRIES})")
                    time.sleep(retry_delay)
                    # Exponential backoff
                    retry_delay = min(retry_delay * 2, MAX_RETRY_DELAY)
                else:
                    raise RuntimeError(
                        f"Failed to get response from chat model after {MAX_RETRIES} retries: "
                        f"API rate limit (429). Please try again in a few moments."
                    )
            else:
                # For non-rate-limit errors, fail immediately
                raise RuntimeError(f"Failed to get response from chat model: {error_str}")
    
    # This should not be reached, but just in case
    raise RuntimeError(f"Failed to get response from chat model: {str(last_error)}") 

