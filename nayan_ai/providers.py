"""Provider adapters used by the Nayan AI router."""
from __future__ import annotations
import json
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ChatProvider(Protocol):
    def generate(self, prompt: str) -> str:
        """Generate a text response for a prompt."""


class GeminiChatProvider:
    """Adapt an existing google-genai chat session to ChatProvider."""
    def __init__(self, chat):
        self.chat = chat

    def generate(self, prompt: str) -> str:
        response = self.chat.send_message(prompt)
        answer = getattr(response, "text", None)
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("Gemini returned an empty response.")
        return answer


class OllamaChatProvider:
    """Call a locally hosted Ollama chat model through its HTTP API."""
    def __init__(self, model: str, base_url: str = "http://127.0.0.1:11434", timeout: float = 90.0):
        if not model or not model.strip():
            raise ValueError("An Ollama model name is required.")
        self.model = model.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        payload = json.dumps({
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }).encode("utf-8")
        request = Request(
            f"{self.base_url}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise RuntimeError(f"Ollama request failed: {error}") from error
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise RuntimeError("Ollama returned an invalid JSON response.") from error
        message = result.get("message") if isinstance(result, dict) else None
        answer = message.get("content") if isinstance(message, dict) else None
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("Ollama returned an empty response.")
        return answer
