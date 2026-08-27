import httpx
import json
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from config import config


class OpenRouterClient:
    def __init__(self):
        self.base_url = config.OPENROUTER_BASE_URL
        self.api_key = config.OPENROUTER_KEY
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "AI RPG Game"
        }

    async def chat_completion(
        self,
        model: str,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict[str, Any]]] = None,
        stream: bool = False,
        max_tokens: int = 4000,
        temperature: float = 0.7
    ):
        """
        Make a chat completion request to OpenRouter
        Returns: Dict when stream=False, AsyncGenerator when stream=True
        """
        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        if stream:
            return self._stream_completion(payload)
        else:
            return await self._single_completion(payload)

    async def _single_completion(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Non-streaming completion with retry logic"""
        max_retries = 3
        base_delay = 1.0

        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=120.0) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json=payload
                    )
                    response.raise_for_status()
                    return response.json()

            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:  # Rate limit
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        print(f"Rate limited, retrying in {delay}s...")
                        await asyncio.sleep(delay)
                        continue
                elif e.response.status_code >= 500:  # Server error
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        print(f"Server error, retrying in {delay}s...")
                        await asyncio.sleep(delay)
                        continue
                raise

            except httpx.TimeoutException:
                if attempt < max_retries - 1:
                    delay = base_delay * (2 ** attempt)
                    print(f"Request timeout, retrying in {delay}s...")
                    await asyncio.sleep(delay)
                    continue
                raise

            except Exception as e:
                print(f"OpenRouter API error: {e}")
                raise

        raise Exception("Max retries exceeded")

    async def _stream_completion(self, payload: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Streaming completion with error handling"""
        payload["stream"] = True
        max_retries = 2

        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=120.0) as client:
                    async with client.stream(
                        "POST",
                        f"{self.base_url}/chat/completions",
                        headers=self.headers,
                        json=payload
                    ) as response:
                        response.raise_for_status()
                        async for line in response.aiter_lines():
                            if line.startswith("data: "):
                                data = line[6:]
                                if data == "[DONE]":
                                    break
                                try:
                                    chunk = json.loads(data)
                                    if "choices" in chunk and len(chunk["choices"]) > 0:
                                        delta = chunk["choices"][0].get("delta", {})
                                        if "content" in delta:
                                            yield delta["content"]
                                        if "tool_calls" in delta:
                                            yield json.dumps({"tool_calls": delta["tool_calls"]})
                                except json.JSONDecodeError:
                                    continue
                        return  # Success, exit retry loop

            except (httpx.HTTPStatusError, httpx.TimeoutException) as e:
                if attempt < max_retries - 1:
                    print(f"Stream error, retrying... ({e})")
                    await asyncio.sleep(2 ** attempt)
                    continue
                else:
                    print(f"Stream failed after retries: {e}")
                    raise

    async def generate_image(
        self,
        prompt: str,
        model: Optional[str] = None,
        size: str = "1024x1024"
    ) -> str:
        """
        Generate an image using OpenRouter with retry logic
        Returns base64 encoded image data or URL
        """
        if model is None:
            model = config.IMAGE_MODEL

        payload = {
            "model": model,
            "prompt": prompt,
            "n": 1,
            "size": size,
            "aspect_ratio": "1:1",
            "image_config": {"aspect_ratio": "1:1"},
        }

        max_retries = 2
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=180.0) as client:
                    response = await client.post(
                        f"{self.base_url}/images/generations",
                        headers=self.headers,
                        json=payload
                    )
                    response.raise_for_status()
                    result = response.json()

                    # Return the URL or base64 data
                    if "data" in result and len(result["data"]) > 0:
                        return result["data"][0].get("url") or result["data"][0].get("b64_json")

                    return None

            except (httpx.HTTPStatusError, httpx.TimeoutException) as e:
                if attempt < max_retries - 1:
                    print(f"Image generation error, retrying... ({e})")
                    await asyncio.sleep(2 ** attempt)
                    continue
                else:
                    print(f"Image generation failed after retries: {e}")
                    return None  # Return None to trigger placeholder

            except Exception as e:
                print(f"Unexpected image generation error: {e}")
                return None

    async def quick_summary(self, text: str, max_words: int = 7) -> str:
        """
        Generate a quick summary for agent status
        """
        messages = [
            {
                "role": "system",
                "content": f"You are a summarizer. Summarize the following text in {max_words} words or less. Be concise and active voice."
            },
            {
                "role": "user",
                "content": text
            }
        ]

        response = await self.chat_completion(
            model=config.DM_MODEL,  # Use fast model for summaries
            messages=messages,
            max_tokens=20,
            temperature=0.3
        )

        if "choices" in response and len(response["choices"]) > 0:
            return response["choices"][0]["message"]["content"].strip()

        return "Processing..."


# Global client instance
openrouter_client = OpenRouterClient()
