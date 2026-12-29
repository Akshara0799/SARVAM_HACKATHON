import asyncio
from types import SimpleNamespace

from app.ai import SarvamClient, resolve_speech_voice


class MockSpeechToText:
    def __init__(self):
        self.request = None

    async def transcribe(self, **kwargs):
        self.request = kwargs
        return SimpleNamespace(
            request_id="req-123",
            transcript="नमस्ते",
            language_code="hi-IN",
            language_probability=0.99,
            timestamps=None,
            words=[],
            segments=[],
        )


class MockTextToSpeech:
    def __init__(self):
        self.request = None

    async def convert(self, **kwargs):
        self.request = kwargs
        return SimpleNamespace(audios=["bW9ja3dhdg=="])


def test_official_sdk_mocked_transcribe_payload():
    client = SarvamClient("test-key")
    stt = MockSpeechToText()
    client.client = SimpleNamespace(speech_to_text=stt)

    result = asyncio.run(client.transcribe(b"RIFF", "voice.wav", "hi-IN"))

    assert stt.request["model"] == "saaras:v4"
    assert stt.request["mode"] == "transcribe"
    assert stt.request["language_code"] == "hi-IN"
    assert stt.request["file"][0] == "voice.wav"
    assert stt.request["file"][1] == b"RIFF"
    assert result["transcript"] == "नमस्ते"


def test_official_sdk_mocked_synthesize_payload():
    client = SarvamClient("test-key")
    tts = MockTextToSpeech()
    client.client = SimpleNamespace(text_to_speech=tts)

    audio = asyncio.run(client.synthesize(
        "नमस्ते", "hi-IN", "ishita_hi_edtech", "bulbul:v4-flash", 1.0
    ))

    assert tts.request == {
        "text": "नमस्ते",
        "language_code": "hi-IN",
        "speaker": "ishita_hi_edtech",
        "model": "bulbul:v4-flash",
        "pace": 1.0,
    }
    assert audio == "bW9ja3dhdg=="


def test_default_speech_voices_use_verified_model_personas():
    assert resolve_speech_voice("ta-IN", "bulbul:v4-flash", None) == (
        "aravind_ta_ads",
        "bulbul:v4-flash",
    )
    assert resolve_speech_voice("ml-IN", "bulbul:v4-flash", None) == (
        "ishita",
        "bulbul:v3",
    )
