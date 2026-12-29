# Demo script

1. Open the landing page and introduce SkillSprint as a multilingual learning companion.
2. Choose **Start learning**. Enter a name, a skill such as Python, a goal, starting level, daily time, and a preferred language.
3. Show the generated roadmap, open a lesson, and mark it complete.
4. Open the tutor and ask a follow-up question in the selected language. Use the microphone when a Sarvam API key is configured; play a tutor response to demonstrate Bulbul speech.
5. Open a lesson and choose **Quiz me on this**. Get one or two questions wrong on purpose, then discuss the feedback.
6. Open Progress to show topic mastery, then choose **Retry missed questions**, answer them correctly, and show mastery go up.

Without `SARVAM_API_KEY`, describe text/roadmap/quiz output as development fallback. Do not claim speech transcription or synthesis works in that mode; those endpoints return `503`.
