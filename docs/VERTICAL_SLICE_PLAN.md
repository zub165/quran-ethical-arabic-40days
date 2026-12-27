# 40-Day Quranic Ethical Arabic — Vertical Slice Plan

## Goal
Deliver a working 5-day / 125-word vertical slice that proves the core learning loop before scaling to 1000 words and 40 days.

**Slice scope:** 1 ethics theme ("Speech ethics & truth"), Days 1–5, 25 lemmas/day, 5 ayahs total, one end-to-end daily loop.

## What "done" looks like (vertical slice)
A user can:
1. Open the app (Android/iOS/Web) and see the 40-day path with every day open.
2. Download/load a versioned content manifest (bundled locally for MVP, remote-ready).
3. Start Day 1 and see 25 new word cards tied to a short ayah (word-by-word).
4. Tap a word to see root, pattern, gloss, ethics note, and play model audio (or TTS fallback).
5. Complete a review session (FSRS-scheduled; Day 1 seeds the first cards).
6. Do a writing drill: trace/copy 5 target words and type/write one short sentence.
7. Do a speaking drill: listen to 3 model phrases, record, see ASR transcript + self-score.
8. See progress updated (words seen, reviews due, day completion).

## Work breakdown

### 1. Content pipeline (manual for slice, automated later)
- [ ] Pick 5 ayahs around truth/speech ethics (e.g., 2:42, 33:70, 17:53, 4:9, 49:11-12 excerpt / or suitable short ayahs). *Requires scholarly confirmation.*
- [ ] For each ayah, fetch word-by-word data (Quran.com API v4, `words=true`) and capture `text_uthmani`, `text_imlaei`, `translation`, `transliteration`, `verse_key`, `position`.
- [ ] Join morphology (root, lemma, pattern/POS) from QUL / Quranic Arabic Corpus export for the selected verses.
- [ ] Select 25 lemmas/day (125 total) prioritized by frequency + theme relevance; mark 40 as "production" (writing/speaking) and rest "recognition".
- [ ] Author per-word ethics note, simple meaning, example sentence (fusha), and 3 speaking prompts/day.
- [ ] Human review: Arabic teacher + Quran/tafsir reviewer sign off on meanings, harakat, and ethics framing.
- [ ] Generate audio: word audio + phrase audio (TTS-generated placeholder acceptable for slice; human recitation for production).
- [ ] Publish `manifest.json` + `words.json` + `lessons/dayN.json` as a versioned content pack.

**Output:** `content/packs/day1/` (and day2-5) validated against schemas.

### 2. App foundation
- [ ] Flutter project (Android/iOS/Web) — done (scaffolded).
- [ ] Dependencies: `flutter_riverpod`, `go_router`, `drift`/`drift_flutter`, `dio`, `connectivity_plus`, `just_audio`, `flutter_tts`, `speech_to_text`, `fsrs`, `intl`, `path_provider`.
- [ ] Folder structure: feature-first (`features/lesson`, `review`, `writing`, `speaking`, `progress`, `content_sync`).
- [ ] Theme: RTL-aware Arabic text styles (Amiri/Noto Naskh), English LTR shell, Material 3.
- [ ] Routing: `/` home, `/lesson/:day`, `/review`, `/writing/:day`, `/speaking/:day`, `/progress`.

### 3. Content & data layer
- [ ] Define Dart models matching JSON schemas (`Word`, `Lesson`, `Manifest`, `Skill`, `DailyPlan`).
- [ ] Bundle sample content pack in `assets/content/` for offline-first MVP.
- [ ] `ContentRepository`: load manifest from bundled asset; swap to remote (CDN/Supabase Storage) behind same interface.
- [ ] Drift tables: `words`, `lessons`, `cards` (FSRS state), `review_logs`, `progress`, `content_meta` (version).
- [ ] Content sync: fetch manifest → compare version → upsert → mark cached.

### 4. Learning loop screens (the slice)
- [ ] **Home / Today**: 40-day ring, Day 1 card, "due reviews" count, CTA "Start Day 1".
- [ ] **Lesson**: ayah header + word-by-word row (Uthmani). Tap word → bottom sheet (root, pattern, gloss, ethics note, audio button). "Mark learned" adds FSRS cards.
- [ ] **Review**: FSRS due queue. Show prompt (Arabic→meaning / meaning→Arabic / audio). Rate Again/Hard/Good/Easy. Persist next-due.
- [ ] **Writing**: show target word with stroke/model; canvas to trace; text field to type sentence. Self-check reveal. (ML Kit digital ink later; canvas+compare fallback for web.)
- [ ] **Speaking**: play model audio/TTS; record; show ASR transcript; similarity/self-score; save attempt.
- [ ] **Progress**: words learned, retention estimate, streak, skill mastery bars.

### 5. FSRS & mastery
- [ ] Create FSRS card per word when introduced (state = New).
- [ ] On review, call `Scheduler.reviewCard` and persist `Card` state + `ReviewLog`.
- [ ] Daily plan = due reviews + new words (cap new cards/day = 25).
- [ ] Skill mastery: simple accuracy/retention thresholds from manifest; unlock next skill/day when met.

### 6. Audio / speech / writing services
- [ ] `AudioService` (just_audio): play bundled/remote word & ayah audio; speed control.
- [ ] `TtsService` (flutter_tts): Arabic fallback, phrase playback.
- [ ] `SpeechService` (speech_to_text): `ar` locale, confidence, graceful fallback to self-rating.
- [ ] `WritingService`: MVP = show model + canvas capture + self-check; Phase 3 adds ML Kit (mobile) / stroke matcher (web).

### 7. QA / release hardening
- [ ] RTL audit (Uthmani harakat, mixed LTR/RTL UI).
- [ ] Offline test: airplane mode after first load.
- [ ] Web test: Chrome + Safari (audio autoplay, speech recognition support).
- [ ] Accessibility: font scaling, contrast, screen-reader labels.
- [ ] Content review gate: no unpublished content without reviewer sign-off flag.

## Architecture decisions (locked for slice)
| Decision | Choice | Rationale |
|---|---|---|
| Content source of truth | Versioned JSON manifest + packs | Online updatable, offline cacheable, no hard-coded lessons |
| Local DB | Drift (SQLite / IndexedDB on web) | Relational, migrations, web support |
| State | Riverpod | Async-friendly, testable |
| Scheduling | FSRS (`fsrs` package) | Evidence-based spacing, cross-platform including WASM |
| Quran display | `text_uthmani` primary, `text_imlaei` study mode | Fidelity + readability |
| Speaking scoring | ASR transcript + similarity + self-rating | Honest feedback; ASR unreliable alone |
| Writing scoring | Self-check MVP, ML Kit later | Web has no ML Kit; don't block loop |

## Milestones (suggested)
- **M1 (Week 1-2):** Content schema + Day 1 pack (25 words, reviewed) + app shell + lesson screen reading real content.
- **M2 (Week 3-4):** FSRS review + progress persistence + Days 2-5 content.
- **M3 (Week 5-6):** Speaking + writing drills + audio/TTS.
- **M4 (Week 7-8):** Remote manifest sync (Supabase Storage) + auth/progress sync + polish.
- **M5 (Week 9-10):** Scholar review of full 125, beta, store/web deploy.

## Risks to watch
- **Scholarly accuracy**: block publish on review. Never auto-generate meanings/ethics notes without human sign-off.
- **Scope creep to 1000 words**: only scale after the 125-word loop metrics look good (completion, retention, pronunciation attempts).
- **Web speech/handwriting gaps**: feature-detect and fall back gracefully; never gate lesson completion.
- **Font/rendering**: test Uthmani harakat on all targets early (Day 1).

## Immediate next tasks (this repo)
1. Add content JSON schemas and a sample Day 1 pack (placeholder content marked `reviewed: false`).
2. Wire Flutter skeleton: models, content loader, home + lesson + review screens.
3. Persist FSRS state in Drift.
4. Replace placeholders with scholar-reviewed content.
