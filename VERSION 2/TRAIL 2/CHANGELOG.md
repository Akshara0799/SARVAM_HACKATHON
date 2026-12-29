# Changelog

## 2.0.0 - 2026-12-29

- Roadmaps, lessons and quizzes now use the learner's language and level.
- Quizzes can be written from one lesson. Missed questions can be tried again.
- Topic mastery comes from quiz answers instead of completed lessons.
- AI replies wrapped in code fences no longer fail, and an unusable reply is tried once more.
- Tutor instructions no longer appear inside the learner's saved messages.
- Lessons and tutor replies show formatted text, tables and code.
- Lesson dates follow the learner's time zone.

## 1.0.0 - 2026-12-28

- Created the SkillSprint AI learning workspace with responsive landing, onboarding, dashboard, roadmap, tutor, quiz, and progress pages.
- Added the FastAPI and SQLite backend with learner, roadmap, conversation, speech, quiz, and progress endpoints.
- Integrated Sarvam chat and voice services with a clearly disclosed development fallback for text features and explicit `503` responses for speech without credentials.
- Added setup, architecture, demo, environment, and deployment documentation.
