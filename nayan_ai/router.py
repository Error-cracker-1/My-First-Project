"""Deterministic routing between cloud and local language-model providers."""
from __future__ import annotations
from .providers import ChatProvider


class ProviderRoutingError(RuntimeError):
    """Raised when every configured provider fails."""
    def __init__(self, primary_error: Exception, fallback_error: Exception | None = None):
        self.primary_error = primary_error
        self.fallback_error = fallback_error
        message = f"Primary AI provider failed: {primary_error}"
        if fallback_error is not None:
            message += f"; fallback provider failed: {fallback_error}"
        super().__init__(message)


class NayanAIRouter:
    """Route prompts through cloud-first or local-first provider strategies."""
    STRATEGIES = {"cloud_first", "local_first"}

    def __init__(self, cloud_provider: ChatProvider | None, local_provider: ChatProvider | None, strategy: str = "cloud_first"):
        if strategy not in self.STRATEGIES:
            raise ValueError(f"strategy must be one of {sorted(self.STRATEGIES)}")
        if cloud_provider is None and local_provider is None:
            raise ValueError("At least one AI provider must be configured.")
        self.cloud_provider = cloud_provider
        self.local_provider = local_provider
        self.strategy = strategy

    def generate(self, prompt: str) -> str:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")
        ordered = (
            (self.cloud_provider, self.local_provider)
            if self.strategy == "cloud_first"
            else (self.local_provider, self.cloud_provider)
        )
        available = [provider for provider in ordered if provider is not None]
        try:
            answer = available[0].generate(prompt)
            if not isinstance(answer, str) or not answer.strip():
                raise RuntimeError("AI provider returned an empty response.")
            return answer
        except Exception as primary_error:
            if len(available) == 1:
                raise ProviderRoutingError(primary_error) from primary_error
            try:
                answer = available[1].generate(prompt)
                if not isinstance(answer, str) or not answer.strip():
                    raise RuntimeError("AI fallback provider returned an empty response.")
                return answer
            except Exception as fallback_error:
                raise ProviderRoutingError(primary_error, fallback_error) from fallback_error
