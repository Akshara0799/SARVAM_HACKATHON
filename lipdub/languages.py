"""Languages accepted by Sarvam's Dubbing API."""

TARGET_LANGUAGES = {
    "hi-IN": "Hindi",
    "ta-IN": "Tamil",
    "te-IN": "Telugu",
    "bn-IN": "Bengali",
    "gu-IN": "Gujarati",
    "kn-IN": "Kannada",
    "ml-IN": "Malayalam",
    "mr-IN": "Marathi",
    "or-IN": "Odia",
    "pa-IN": "Punjabi",
    "as-IN": "Assamese",
    "en-IN": "English (India)",
}

# The Dubbing API accepts 38 source languages. These are the ones the app
# offers, and any other code from the Sarvam docs can be passed on the CLI.
SOURCE_LANGUAGES = {"auto": "Detect automatically", **TARGET_LANGUAGES}

REGISTERS = (
    "auto",
    "modern-colloquial",
    "classic-colloquial",
    "common-indic",
    "formal",
    "academic",
)


def check_languages(source: str, targets: list[str]) -> None:
    """Catch the mistakes the API would reject, before anything is uploaded."""
    if not targets:
        raise ValueError("Choose at least one target language.")
    unknown = [code for code in targets if code not in TARGET_LANGUAGES]
    if unknown:
        raise ValueError(
            f"Unsupported target language: {', '.join(unknown)}. "
            f"Choose from {', '.join(TARGET_LANGUAGES)}."
        )
    if len(set(targets)) != len(targets):
        raise ValueError("The same target language is listed twice.")
    if source in targets:
        raise ValueError("The source language cannot also be a target language.")
