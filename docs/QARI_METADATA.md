# Qari metadata and audio

The app reads the public [Quran.com recitation catalogue](https://api.quran.com/api/v4/resources/recitations?language=en). The catalogue supplies ayah recitation IDs, names and styles. Verse audio is resolved on demand and cached for the current session.

If the catalogue is unavailable, the app offers a small curated list. If verse resolution fails, known recordings can use [EveryAyah](https://everyayah.com/recitations_pages.html) folders. Streaming still requires internet access. An unknown reciter never falls back to another voice.

Chapter-reciter IDs come from a separate catalogue and cannot be substituted for ayah recitation IDs. The chapter URL helper requires a chapter-reciter ID.

## Further sources

- [Quran Foundation audio documentation](https://api-docs.quran.foundation/docs/sdk/javascript/audio/) describes audio URLs and the authenticated Content API.
- [MP3Quran API](https://docs.mp3quran.net/quickstart) offers a free read-only catalogue and timing data without a key. It is a potential additional integration and is not currently used by the app.
- [EveryAyah file index](https://everyayah.com/data/) lists available recording folders.

Public access does not establish permission to redistribute recordings. Confirm usage terms and attribution with the relevant providers before publishing or bundling audio. The legacy Quran.com public endpoint may change; production integration with Quran Foundation requires its documented access process.

The Qari audio is for Quran verses. Guided practice phrases require their own recordings and are not presented as Qari recitations.
