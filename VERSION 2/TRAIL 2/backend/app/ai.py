import json
import re
from typing import Any, Protocol

import httpx
from sarvamai import AsyncSarvamAI
from sarvamai.core.api_error import ApiError

from .config import settings

V4_SPEAKERS = {
    "en-IN": "simran_en_edtech",
    "hi-IN": "ishita_hi_edtech",
    "bn-IN": "arnab_bn_conversation",
    "gu-IN": "pooja_gu_conversational",
    "kn-IN": "chaitra_kn_conversation",
    "mr-IN": "ishita_mr_conversational",
    "pa-IN": "anand_pa_conversation",
    "ta-IN": "aravind_ta_ads",
    "te-IN": "kavitha_te_conversation",
}


def resolve_speech_voice(language_code: str, model: str, speaker: str | None) -> tuple[str, str]:
    if speaker:
        return speaker, model
    if model == "bulbul:v4-flash":
        voice = V4_SPEAKERS.get(language_code)
        if voice:
            return voice, model
        # SDK 0.1.52 predates the documented Malayalam and Odia v4 personas.
        return "ishita", "bulbul:v3"
    return "ishita", model


class AIUpstreamError(RuntimeError):
    def __init__(self, status_code: int, detail: Any):
        super().__init__(str(detail))
        self.status_code = status_code
        self.detail = detail


def parse_json_object(raw: str) -> dict[str, Any]:
    """Read a JSON object from a model reply, tolerating code fences or text around it."""
    text = re.sub(r"<think>.*?</think>", "", raw, flags=re.S)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("No JSON object in the reply")
    return json.loads(text[start:end + 1])


class AIClient(Protocol):
    async def chat(self, messages: list[dict[str, str]]) -> str: ...
    async def chat_json(self, messages: list[dict[str, str]], name: str, schema: dict[str, Any]) -> dict[str, Any]: ...
    async def transcribe(self, audio: bytes, filename: str, language_code: str = "unknown") -> dict[str, Any]: ...
    async def synthesize(self, text: str, language_code: str, speaker: str, model: str, pace: float) -> str: ...


class SarvamClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key if api_key is not None else settings.sarvam_api_key
        self.client = AsyncSarvamAI(api_subscription_key=self.api_key)

    async def _complete(self, messages: list[dict[str, str]], **options: Any) -> str:
        try:
            response = await self.client.chat.completions_v2(
                model=settings.sarvam_chat_model, messages=messages, reasoning_effort="low",
                max_tokens=4096, **options,
            )
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code or 502, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": str(exc)}) from exc
        content = response.choices[0].message.content if response.choices else None
        return re.sub(r"<think>.*?</think>", "", content or "", flags=re.S).strip()

    async def chat(self, messages: list[dict[str, str]]) -> str:
        reply = await self._complete(messages)
        if not reply:
            raise AIUpstreamError(502, {"message": "Sarvam sent an empty reply. Please try again."})
        return reply

    async def chat_json(self, messages: list[dict[str, str]], name: str, schema: dict[str, Any]) -> dict[str, Any]:
        """Ask for JSON that follows `schema`. An unreadable reply comes back as an empty object."""
        reply = await self._complete(messages, temperature=0.4, response_format={
            "type": "json_schema", "json_schema": {"name": name, "schema": schema, "strict": True}})
        try:
            return parse_json_object(reply)
        except ValueError:
            return {}

    async def transcribe(self, audio: bytes, filename: str, language_code: str = "unknown") -> dict[str, Any]:
        try:
            response = await self.client.speech_to_text.transcribe(
                file=(filename, audio),
                model="saaras:v4",
                mode="transcribe",
                language_code=language_code,
            )
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": str(exc)}) from exc
        return {
            "request_id": getattr(response, "request_id", None),
            "transcript": response.transcript,
            "language_code": getattr(response, "language_code", None),
            "language_probability": getattr(response, "language_probability", None),
            "timestamps": getattr(response, "timestamps", None),
            "words": getattr(response, "words", None),
            "segments": getattr(response, "segments", None),
        }

    async def synthesize(self, text: str, language_code: str, speaker: str, model: str, pace: float) -> str:
        try:
            response = await self.client.text_to_speech.convert(
                text=text,
                language_code=language_code,
                speaker=speaker,
                model=model,
                pace=pace,
            )
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": str(exc)}) from exc
        audios = getattr(response, "audios", None) or []
        if not audios:
            raise AIUpstreamError(502, {"message": "Sarvam returned no audio"})
        return audios[0]


class FallbackAI:
    async def chat(self, messages: list[dict[str, str]]) -> str:
        return (
            "Development mode: a live Sarvam tutor response is unavailable without "
            "SARVAM_API_KEY. Your message is saved; connect a key to get a personalized answer."
        )

    async def chat_json(self, messages: list[dict[str, str]], name: str, schema: dict[str, Any]) -> dict[str, Any]:
        return {}  # The caller uses its labelled development content instead.

    async def transcribe(self, audio: bytes, filename: str, language_code: str = "unknown") -> dict[str, Any]:
        raise RuntimeError("Speech fallback is not allowed")

    async def synthesize(self, text: str, language_code: str, speaker: str, model: str, pace: float) -> str:
        raise RuntimeError("Speech fallback is not allowed")


def get_ai_client() -> AIClient:
    if settings.sarvam_api_key:
        return SarvamClient()
    if settings.dev_fallback:
        return FallbackAI()
    raise AIUpstreamError(503, {"message": "SARVAM_API_KEY is not configured"})
