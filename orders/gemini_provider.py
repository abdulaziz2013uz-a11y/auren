import json
import os
import socket
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Sequence

from .ai_assistant import AIProviderError, AIProviderNotConfigured, AIProviderTimeout


GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
REQUEST_TIMEOUT_SECONDS = 20
MAX_RESPONSE_BYTES = 1_000_000


class GeminiProvider:
    def __init__(self) -> None:
        self.api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.model = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash").strip()
        if not self.api_key:
            raise AIProviderNotConfigured("GEMINI_API_KEY is not configured.")
        if not self.model:
            raise AIProviderError("GEMINI_MODEL must not be empty.")

    def generate_reply(
        self,
        messages: Sequence[dict[str, str]],
        language: str,
        instructions: str,
    ) -> str:
        model = urllib.parse.quote(self.model, safe="")
        request = urllib.request.Request(
            f"{GEMINI_API_URL}/{model}:generateContent",
            data=json.dumps({
                "systemInstruction": {
                    "parts": [{
                        "text": (
                            f"{instructions}\n"
                            f"Respond in {'Uzbek' if language == 'uz' else 'English'}."
                        )
                    }]
                },
                "contents": [
                    {
                        "role": "model" if item["role"] == "assistant" else "user",
                        "parts": [{"text": item["content"]}],
                    }
                    for item in messages
                ],
                "generationConfig": {"maxOutputTokens": 512},
            }).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key,
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                body = response.read(MAX_RESPONSE_BYTES + 1)
        except urllib.error.HTTPError as error:
            if error.code in {408, 504}:
                raise AIProviderTimeout("Gemini request timed out.") from None
            raise AIProviderError(f"Gemini returned HTTP {error.code}.") from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise AIProviderTimeout("Gemini request timed out.") from None
            raise AIProviderError("Gemini request failed.") from None
        except (TimeoutError, socket.timeout):
            raise AIProviderTimeout("Gemini request timed out.") from None
        except OSError:
            raise AIProviderError("Gemini request failed.") from None

        if len(body) > MAX_RESPONSE_BYTES:
            raise AIProviderError("Gemini response exceeded the size limit.")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise AIProviderError("Gemini returned an invalid response.") from None

        candidates = payload.get("candidates") if isinstance(payload, dict) else None
        if not isinstance(candidates, list) or not candidates:
            raise AIProviderError("Gemini returned no response candidates.")
        if not isinstance(candidates[0], dict):
            raise AIProviderError("Gemini returned an invalid response candidate.")
        content = candidates[0].get("content")
        parts = content.get("parts") if isinstance(content, dict) else None
        if not isinstance(parts, list):
            raise AIProviderError("Gemini returned no response text.")

        reply = "\n".join(
            part["text"]
            for part in parts
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        ).strip()
        if not reply:
            raise AIProviderError("Gemini returned no response text.")
        return reply
