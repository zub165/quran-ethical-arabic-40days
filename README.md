# Quranic Arabic in 40 Days (Ethics-focused)

A Flutter (Android/iOS/Web) app blueprint + MVP vertical slice for learning **1,000 Quranic Arabic lemmas in 40 days** through an ethics lens (truth, mercy, justice, patience, gratitude, etc.).

## What this repo contains

- `docs/VERTICAL_SLICE_PLAN.md` — concrete plan for a 5-day / 125-word vertical slice.
- `content/schema/` — JSON schemas for the versioned curriculum manifest, word entries, and daily lessons.
- `content/packs/day1/` — sample Day 1 content pack (Speech ethics & truth, 25 lemmas, ayah 33:70). **Sample content is `reviewed: false` and must be scholar-reviewed before publishing.**
- `app/` — Flutter app skeleton (Riverpod + go_router) with the core learning loop:
  - Home (40-day path)
  - Lesson (word-by-word ayah + tap-to-inspect root/pattern/ethics note)
  - Review (flashcard loop; MVP in-memory, production = FSRS + Drift)
  - Writing (trace/copy + sentence prompt; MVP self-check)
  - Speaking (shadow/record prompts; MVP self-assessment)

## Key design

- **Metadata-driven curriculum**: lessons are generated from a versioned online manifest/content pack (not hard-coded), so curriculum can update without an app release.
- **Recognition-first**: all 1000 words for recognition; ~300-400 for active writing/speaking production.
- **Honest outcomes**: positioned as *Quranic Arabic foundations*, not fluency in 40 days.
- **Human review required**: Arabic/tafsir review gate before publishing any content.

## Run locally

```bash
cd app
flutter pub get
flutter run -d chrome   # or ios / android
```

## Content format

See `content/schema/` and `content/packs/day1/`. The app currently loads bundled assets from `app/assets/content/`.

## Status

The app now ships a complete 40-day loop: 1,000 lemmas, one ayah per day, review, writing, and speaking. All 40 days are open. Progress, completion, and ratings persist on device. Phrase audio uses device Arabic TTS; ayah audio uses online Qari recitation. Sample content remains `reviewed: false` until scholar review.
