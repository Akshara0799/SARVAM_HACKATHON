"""Checks what the official SDK actually puts on the wire, using a fake HTTP transport."""

import asyncio
import json

import httpx
import pytest

from app.ai import AIUpstreamError, SarvamClient, parse_json_object, resolve_speech_voice
from app.partner import LANGUAGE_NAMES as LANGUAGES
from app.partner import REPLY_SCHEMA


def client_with(handler) -> SarvamClient:
    SarvamClient._audio_cache.clear()
    return SarvamClient("test-key", httpx.AsyncClient(transport=httpx.MockTransport(handler)))


def completion(content):
    return httpx.Response(200, json={
        "id": "1", "object": "chat.completion", "created": 1, "model": "sarvam-105b",
        "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}],
        "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}})


def test_chat_request_and_reply():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return completion('```json\n{"text": "నమస్కారం"}\n```')

    result = asyncio.run(client_with(handler).chat_json([{"role": "user", "content": "hi"}], "partner_reply", REPLY_SCHEMA))
    assert result == {"text": "నమస్కారం"}
    assert sent[0]["response_format"] == {"type": "json_schema", "json_schema": {
        "name": "partner_reply", "schema": REPLY_SCHEMA, "strict": True}}


@pytest.mark.parametrize("content", [None, "", "not json", '{"text": "cut of'])
def test_unusable_chat_reply_becomes_a_clear_error(content):
    with pytest.raises(AIUpstreamError) as error:
        asyncio.run(client_with(lambda request: completion(content)).chat_json([{"role": "user", "content": "hi"}], "x", {}))
    assert error.value.status_code == 502


def test_transcribe_request():
    sent = []

    def handler(request):
        sent.append(request.content)
        return httpx.Response(200, json={"request_id": "1", "transcript": "नमस्ते", "language_code": "hi-IN"})

    result = asyncio.run(client_with(handler).transcribe(b"RIFF", "speech.webm", "hi-IN"))
    assert result["transcript"] == "नमस्ते"
    for part in (b"saaras:v4", b"transcribe", b"hi-IN", b'filename="speech.webm"', b"RIFF"):
        assert part in sent[0]


def test_synthesize_request_is_cached():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"request_id": "1", "audios": ["bW9jaw=="]})

    client = client_with(handler)
    for _ in range(2):
        assert asyncio.run(client.synthesize("नमस्ते", "hi-IN", 0.7)) == "bW9jaw=="
    assert len(sent) == 1
    assert {"text": "नमस्ते", "speaker": "ishita_hi_edtech", "model": "bulbul:v4-flash", "pace": 0.7}.items() <= sent[0].items()
    assert "hi-IN" in sent[0].values()


def test_every_language_has_a_voice():
    for code in LANGUAGES:
        speaker, model = resolve_speech_voice(code)
        assert speaker and model
    assert resolve_speech_voice("ml-IN") == ("ishita", "bulbul:v3")


def test_parse_json_object_ignores_surrounding_text():
    assert parse_json_object('<think>{x}</think>Here: {"a": 1} done') == {"a": 1}
