"""LLM client protocol and concrete OpenRouter / Ollama adapters."""

from __future__ import annotations

import os
from typing import Protocol

import httpx

from derek.config import LLMConfig


class LLMClient(Protocol):
    def complete(self, system: str, user: str) -> str: ...


class OpenRouterClient:
    """OpenAI-compatible client for OpenRouter free models."""

    def __init__(
        self,
        api_key: str,
        model: str = "openrouter/free",
        base_url: str = "https://openrouter.ai/api/v1",
        http_client: httpx.Client | None = None,
    ) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._http = http_client

    def complete(self, system: str, user: str) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if self._http is not None:
            resp = self._http.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
        else:
            with httpx.Client(timeout=120.0) as client:
                resp = client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


class OllamaClient:
    """Local Ollama client for offline fallback."""

    def __init__(
        self,
        model: str = "llama3.2",
        base_url: str = "http://localhost:11434",
        http_client: httpx.Client | None = None,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self._http = http_client

    def complete(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if self._http is not None:
            resp = self._http.post(f"{self.base_url}/api/chat", json=payload)
        else:
            with httpx.Client(timeout=180.0) as client:
                resp = client.post(f"{self.base_url}/api/chat", json=payload)
        resp.raise_for_status()
        return resp.json()["message"]["content"]


def build_llm_client(cfg: LLMConfig) -> LLMClient:
    """Create the configured LLMClient adapter."""
    if cfg.provider == "ollama":
        return OllamaClient(model=cfg.ollama_model, base_url=cfg.ollama_url)
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Export it or set llm.provider: ollama in derek.yaml."
        )
    return OpenRouterClient(api_key=api_key, model=cfg.model)
