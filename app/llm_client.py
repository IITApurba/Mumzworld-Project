"""
OpenRouter LLM Client with retry logic and model fallback.

Design choices:
- Async HTTP via httpx for non-blocking I/O
- Exponential backoff retries (3 attempts)
- Model fallback chain: primary → fallback
- JSON mode enforcement where supported
- Token usage tracking for cost awareness
"""

import json
import os
import time
import httpx
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Free models on OpenRouter — these may change over time
PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "meta-llama/llama-3.3-70b-instruct:free")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "deepseek/deepseek-chat-v3-0324:free")


def _get_api_key() -> str:
    key = os.getenv("OPENROUTER_API_KEY", "")
    if not key or key == "sk-or-v1-your-key-here":
        raise ValueError(
            "OPENROUTER_API_KEY not set. Get a free key at https://openrouter.ai/keys "
            "and add it to your .env file."
        )
    return key


async def call_llm(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    temperature: float = 0.2,
    max_tokens: int = 1500,
    retry_count: int = 3,
) -> dict:
    """
    Call OpenRouter API with retry logic and model fallback.
    
    Returns dict with keys: content, model_used, tokens_used, raw_response
    Raises ValueError on all retries exhausted.
    """
    api_key = _get_api_key()
    models_to_try = [model or PRIMARY_MODEL, FALLBACK_MODEL]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/mumzworld-return-triage",
        "X-Title": "Mumzworld Return Triage Agent",
    }

    last_error = None

    for current_model in models_to_try:
        for attempt in range(retry_count):
            try:
                payload = {
                    "model": current_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "response_format": {"type": "json_object"},
                }

                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        OPENROUTER_API_URL,
                        headers=headers,
                        json=payload,
                    )

                if response.status_code == 429:
                    # Rate limited — wait and retry
                    wait = (2 ** attempt) * 2
                    time.sleep(wait)
                    continue

                response.raise_for_status()
                data = response.json()

                if "error" in data:
                    last_error = f"API error: {data['error']}"
                    continue

                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                
                return {
                    "content": content,
                    "model_used": current_model,
                    "tokens_used": usage.get("total_tokens", 0),
                    "raw_response": data,
                }

            except httpx.HTTPStatusError as e:
                last_error = f"HTTP {e.response.status_code}: {e.response.text[:200]}"
                if e.response.status_code >= 500:
                    wait = (2 ** attempt) * 1
                    time.sleep(wait)
                    continue
                break  # Client errors (4xx) don't retry
            except Exception as e:
                last_error = str(e)
                wait = (2 ** attempt) * 1
                time.sleep(wait)
                continue

        # If primary model failed all retries, try fallback
        continue

    raise ValueError(f"All models and retries exhausted. Last error: {last_error}")


def parse_json_response(content: str) -> dict:
    """
    Parse JSON from LLM response, handling common formatting issues.
    
    LLMs sometimes wrap JSON in markdown code blocks or add trailing text.
    This function handles those cases gracefully.
    """
    content = content.strip()
    
    # Remove markdown code blocks if present
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    content = content.strip()

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # Try to find JSON object in the response
        start = content.find("{")
        end = content.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(content[start:end])
            except json.JSONDecodeError:
                pass
        raise ValueError(f"Could not parse JSON from LLM response: {content[:200]}")
