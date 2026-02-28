"""
Promptfoo custom Python provider for OpenRouter API.

This provider loads a JSON conversation template (raw.json or optimized.json),
replaces the last user message with the test input, and sends it to OpenRouter.
"""

import json
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"


def call_api(prompt: str, options: dict, context: dict) -> dict:
    """
    Promptfoo Python provider entry point.

    Args:
        prompt: The rendered prompt string (user's test message).
        options: Provider config from promptfooconfig.yaml.
        context: Context object containing test vars.
    """
    config = options.get("config", {})
    template_file = config.get("template", "raw.json")

    # Load conversation template
    try:
        with open(template_file, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except FileNotFoundError:
        return {"error": f"Template file not found: {template_file}"}

    # Find and replace the last user message
    messages = payload["messages"]
    user_msg_index = None
    for i in range(len(messages) - 1, -1, -1):
        if messages[i]["role"] == "user":
            user_msg_index = i
            break

    if user_msg_index is None:
        return {"error": "No user message found in template"}

    # Format as roleplay user input ({{user}} is a literal RP tag, not a template var)
    messages[user_msg_index]["content"] = "{{user}}: \"" + prompt + "\""

    # Call OpenRouter API
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return {"error": "OPENROUTER_API_KEY not set in environment"}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/prompt-compare",
    }

    # Build the request payload (only send API-relevant fields)
    request_body = {
        "model": payload.get("model", "mistralai/mistral-small-creative"),
        "messages": messages,
        "max_tokens": payload.get("max_tokens", 4096),
        "temperature": payload.get("temperature", 1),
        "top_p": payload.get("top_p", 0.95),
        "repetition_penalty": payload.get("repetition_penalty", 1),
    }

    try:
        response = httpx.post(
            OPENROUTER_API_URL,
            json=request_body,
            headers=headers,
            timeout=120.0,
        )
        response.raise_for_status()
        result = response.json()
    except httpx.HTTPStatusError as e:
        return {"error": f"API HTTP error {e.response.status_code}: {e.response.text}"}
    except httpx.RequestError as e:
        return {"error": f"Request failed: {str(e)}"}

    if "choices" in result and len(result["choices"]) > 0:
        output = result["choices"][0]["message"]["content"]
        token_usage = result.get("usage", {})
        return {
            "output": output,
            "tokenUsage": {
                "total": token_usage.get("total_tokens", 0),
                "prompt": token_usage.get("prompt_tokens", 0),
                "completion": token_usage.get("completion_tokens", 0),
            },
        }
    elif "error" in result:
        return {"error": json.dumps(result["error"])}
    else:
        return {"error": f"Unexpected API response: {json.dumps(result)}"}
