from __future__ import annotations

import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


OPENAI_COMPATIBLE_PROVIDER_DEFAULTS = {
    "openai": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "openai_compatible": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "compatible": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "custom": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "berget": ("https://api.berget.ai/v1", "gemma-4-31B-it"),
    "deepseek": ("https://api.deepseek.com/v1", "deepseek-chat"),
    "openrouter": ("https://openrouter.ai/api/v1", "openai/gpt-4o-mini"),
    "groq": ("https://api.groq.com/openai/v1", "llama-3.1-8b-instant"),
    "together": ("https://api.together.xyz/v1", "meta-llama/Llama-3.3-70B-Instruct-Turbo"),
    "fireworks": ("https://api.fireworks.ai/inference/v1", "accounts/fireworks/models/llama-v3p1-8b-instruct"),
    "mistral": ("https://api.mistral.ai/v1", "mistral-small-latest"),
    "xai": ("https://api.x.ai/v1", "grok-2-latest"),
    "perplexity": ("https://api.perplexity.ai", "sonar"),
    "siliconflow": ("https://api.siliconflow.cn/v1", "Qwen/Qwen2.5-7B-Instruct"),
    "moonshot": ("https://api.moonshot.cn/v1", "moonshot-v1-8k"),
    "kimi": ("https://api.moonshot.cn/v1", "moonshot-v1-8k"),
    "dashscope": ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen-plus"),
    "qwen": ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen-plus"),
    "zhipu": ("https://open.bigmodel.cn/api/paas/v4", "glm-4-flash"),
    "bigmodel": ("https://open.bigmodel.cn/api/paas/v4", "glm-4-flash"),
    "lmstudio": ("http://localhost:1234/v1", "local-model"),
    "ollama": ("http://localhost:11434/v1", "llama3.1"),
    "vllm": ("http://localhost:8000/v1", "local-model"),
}


class LLMClient:
    """Provider-based LLM client using only the Python standard library."""

    def __init__(self, env_path: str | Path = ".env") -> None:
        load_env_file(env_path)
        self.provider = getenv_any("LLM_PROVIDER", default="openai_compatible").lower()
        self.timeout = parse_timeout(getenv_any("LLM_TIMEOUT", "OPENAI_TIMEOUT", default=""))
        self.adapter = self._build_adapter()

    @property
    def is_configured(self) -> bool:
        return self.adapter.is_configured

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
    ) -> str:
        return self.adapter.generate(system_prompt, user_prompt, temperature)

    def configure_runtime(
        self,
        provider: str,
        api_key: str,
        model: str = "",
        base_url: str = "",
    ) -> None:
        self.provider = provider.lower().strip() or "openai_compatible"
        if api_key:
            os.environ["LLM_API_KEY"] = api_key.strip()
        if model:
            os.environ["LLM_MODEL"] = model.strip()
        else:
            os.environ.pop("LLM_MODEL", None)
        if base_url:
            os.environ["LLM_BASE_URL"] = base_url.strip()
        else:
            os.environ.pop("LLM_BASE_URL", None)
        os.environ["LLM_PROVIDER"] = self.provider
        self.adapter = self._build_adapter()

    def disable_runtime_api(self) -> None:
        for key in (
            "LLM_API_KEY",
            "LLM_BASE_URL",
            "LLM_MODEL",
            "OPENAI_API_KEY",
            "OPENAI_BASE_URL",
            "OPENAI_MODEL",
            "ANTHROPIC_API_KEY",
            "ANTHROPIC_MODEL",
            "GEMINI_API_KEY",
            "GEMINI_MODEL",
        ):
            os.environ.pop(key, None)
        self.provider = "openai_compatible"
        os.environ["LLM_PROVIDER"] = self.provider
        self.adapter = self._build_adapter()

    def configure_local_ollama(
        self,
        model: str = "llama3.1",
        base_url: str = "http://localhost:11434/v1",
    ) -> None:
        self.configure_runtime(
            provider="ollama",
            api_key="ollama-local",
            model=model,
            base_url=base_url,
        )

    def status(self) -> str:
        adapter = self.adapter
        configured = "configured" if self.is_configured else "disabled"
        base_url = getattr(adapter, "base_url", "")
        model = getattr(adapter, "model", "")
        details = [f"provider={self.provider}", f"mode={configured}"]
        if not self.is_configured:
            return ", ".join(details)
        if model:
            details.append(f"model={model}")
        if base_url:
            details.append(f"base_url={base_url}")
        return ", ".join(details)

    def _build_adapter(self) -> "BaseLLMAdapter":
        if self.provider in OPENAI_COMPATIBLE_PROVIDER_DEFAULTS:
            return OpenAICompatibleAdapter(provider=self.provider, timeout=self.timeout)
        if self.provider in {"anthropic", "claude"}:
            return AnthropicAdapter(timeout=self.timeout)
        if self.provider in {"gemini", "google"}:
            return GeminiAdapter(timeout=self.timeout)
        return OpenAICompatibleAdapter(provider=self.provider, timeout=self.timeout)


class BaseLLMAdapter:
    def __init__(self, timeout: float | None) -> None:
        self.timeout = timeout

    @property
    def is_configured(self) -> bool:
        raise NotImplementedError

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> str:
        raise NotImplementedError


class OpenAICompatibleAdapter(BaseLLMAdapter):
    def __init__(self, provider: str, timeout: float | None) -> None:
        super().__init__(timeout)
        default_base_url, default_model = OPENAI_COMPATIBLE_PROVIDER_DEFAULTS.get(
            provider,
            ("https://api.openai.com/v1", "gpt-4o-mini"),
        )
        self.api_key = getenv_any("LLM_API_KEY", "OPENAI_API_KEY")
        self.base_url = getenv_any(
            "LLM_BASE_URL",
            "OPENAI_BASE_URL",
            default=default_base_url,
        ).rstrip("/")
        self.model = getenv_any("LLM_MODEL", "OPENAI_MODEL", default=default_model)

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> str:
        if not self.is_configured:
            return "LLM is not configured. Set LLM_API_KEY or OPENAI_API_KEY to enable generation."

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
        response = post_json(
            f"{self.base_url}/chat/completions",
            payload,
            self.timeout,
            {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )
        choices = response.get("choices", [])
        if not choices:
            return "LLM response did not include any choices."
        content = choices[0].get("message", {}).get("content")
        return str(content).strip() if content else "LLM response did not include message content."


class AnthropicAdapter(BaseLLMAdapter):
    def __init__(self, timeout: float | None) -> None:
        super().__init__(timeout)
        self.api_key = getenv_any("LLM_API_KEY", "ANTHROPIC_API_KEY")
        self.base_url = getenv_any(
            "LLM_BASE_URL",
            "ANTHROPIC_BASE_URL",
            default="https://api.anthropic.com",
        ).rstrip("/")
        self.model = getenv_any(
            "LLM_MODEL",
            "ANTHROPIC_MODEL",
            default="claude-3-5-haiku-latest",
        )
        self.max_tokens = int(getenv_any("LLM_MAX_TOKENS", "ANTHROPIC_MAX_TOKENS", default="1200"))

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> str:
        if not self.is_configured:
            return "LLM is not configured. Set LLM_API_KEY or ANTHROPIC_API_KEY to enable generation."

        payload = {
            "model": self.model,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
            "max_tokens": self.max_tokens,
            "temperature": temperature,
        }
        response = post_json(
            f"{self.base_url}/v1/messages",
            payload,
            self.timeout,
            {
                "x-api-key": self.api_key or "",
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
        )
        parts = response.get("content", [])
        texts = [part.get("text", "") for part in parts if part.get("type") == "text"]
        return "\n".join(texts).strip() or "Anthropic response did not include text content."


class GeminiAdapter(BaseLLMAdapter):
    def __init__(self, timeout: float | None) -> None:
        super().__init__(timeout)
        self.api_key = getenv_any("LLM_API_KEY", "GEMINI_API_KEY")
        self.base_url = getenv_any(
            "LLM_BASE_URL",
            "GEMINI_BASE_URL",
            default="https://generativelanguage.googleapis.com/v1beta",
        ).rstrip("/")
        self.model = getenv_any("LLM_MODEL", "GEMINI_MODEL", default="gemini-2.0-flash")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
    ) -> str:
        if not self.is_configured:
            return "LLM is not configured. Set LLM_API_KEY or GEMINI_API_KEY to enable generation."

        model = urllib.parse.quote(self.model, safe="")
        url = f"{self.base_url}/models/{model}:generateContent?key={self.api_key}"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        response = post_json(
            url,
            payload,
            self.timeout,
            {"Content-Type": "application/json"},
        )
        candidates = response.get("candidates", [])
        if not candidates:
            return "Gemini response did not include any candidates."
        parts = candidates[0].get("content", {}).get("parts", [])
        texts = [part.get("text", "") for part in parts if "text" in part]
        return "\n".join(texts).strip() or "Gemini response did not include text content."


def post_json(
    url: str,
    payload: dict[str, Any],
    timeout: float | None,
    headers: dict[str, str],
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"LLM API HTTP {exc.code}: {error_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach LLM API: {exc.reason}") from exc
    except (TimeoutError, socket.timeout) as exc:
        if timeout is None:
            raise RuntimeError("LLM API timed out") from exc
        raise RuntimeError(f"LLM API timed out after {timeout:g} seconds") from exc
    return json.loads(raw)


def load_env_file(path: str | Path) -> None:
    env_path = Path(path)
    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def getenv_any(*names: str, default: str = "") -> str:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return default


def parse_timeout(value: str) -> float | None:
    cleaned = value.strip()
    if not cleaned:
        return None
    try:
        parsed = float(cleaned)
    except ValueError:
        return None
    if parsed <= 0:
        return None
    return parsed
