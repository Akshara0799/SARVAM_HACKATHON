import json
import re
from collections import OrderedDict
from typing import Any

import httpx
from sarvamai import AsyncSarvamAI
from sarvamai.core.api_error import ApiError

from .config import settings

TTS_MODEL = "bulbul:v4-flash"
STT_MODEL = "saaras:v4"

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


def resolve_speech_voice(language_code: str) -> tuple[str, str]:
    """The (speaker, model) that reads a language aloud."""
    voice = V4_SPEAKERS.get(language_code)
    if voice:
        return voice, TTS_MODEL
    # SDK 0.1.52 lists no Bulbul v4 voices for Malayalam and Odia.
    return "ishita", "bulbul:v3"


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
    value = json.loads(text[start:end + 1])
    if not isinstance(value, dict):
        raise ValueError("The reply is not a JSON object")
    return value


class SarvamClient:
    # Course phrases are replayed often, so recent audio is kept to avoid paying for it twice.
    _audio_cache: OrderedDict[tuple, str] = OrderedDict()
    _audio_cache_size = 200

    def __init__(self, api_key: str | None = None, http_client: httpx.AsyncClient | None = None):
        self.client = AsyncSarvamAI(
            api_subscription_key=api_key if api_key is not None else settings.sarvam_api_key,
            httpx_client=http_client,
        )

    async def chat_json(self, messages: list[dict[str, str]], name: str, schema: dict[str, Any]) -> dict[str, Any]:
        try:
            response = await self.client.chat.completions_v2(
                model=settings.sarvam_chat_model,
                messages=messages,
                temperature=0.4,
                reasoning_effort="low",
                max_tokens=4096,
                response_format={"type": "json_schema",
                                 "json_schema": {"name": name, "schema": schema, "strict": True}},
            )
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code or 502, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": f"Could not reach Sarvam: {exc}"}) from exc
        content = response.choices[0].message.content if response.choices else None
        try:
            return parse_json_object(content or "")
        except ValueError as exc:
            raise AIUpstreamError(502, {"message": "Sarvam sent an incomplete reply. Please try again."}) from exc

    async def transcribe(self, audio: bytes, filename: str, language_code: str) -> dict[str, Any]:
        try:
            response = await self.client.speech_to_text.transcribe(
                file=(filename, audio),
                model=STT_MODEL,
                mode="transcribe",
                language_code=language_code,
            )
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code or 502, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": f"Could not reach Sarvam: {exc}"}) from exc
        return {"transcript": response.transcript or "", "language_code": getattr(response, "language_code", None)}

    async def synthesize(self, text: str, language_code: str, pace: float) -> str:
        key = (text, language_code, pace)
        if key in self._audio_cache:
            self._audio_cache.move_to_end(key)
            return self._audio_cache[key]
        speaker, model = resolve_speech_voice(language_code)
        try:
            response = await self.client.text_to_speech.convert(
                text=text, language_code=language_code, speaker=speaker, model=model, pace=pace)
        except ApiError as exc:
            raise AIUpstreamError(exc.status_code or 502, exc.body) from exc
        except httpx.HTTPError as exc:
            raise AIUpstreamError(502, {"message": f"Could not reach Sarvam: {exc}"}) from exc
        audios = getattr(response, "audios", None) or []
        if not audios:
            raise AIUpstreamError(502, {"message": "Sarvam returned no audio"})
        self._audio_cache[key] = audios[0]
        if len(self._audio_cache) > self._audio_cache_size:
            self._audio_cache.popitem(last=False)
        return audios[0]


def get_ai_client() -> SarvamClient:
    if not settings.live:
        raise AIUpstreamError(503, {"message": "This feature needs SARVAM_API_KEY in backend/.env"})
    return SarvamClient()
