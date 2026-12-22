class LessonWord {
  final int position;
  final String? wordId;
  final String textUthmani;
  final String? textImlaei;
  final String? transliteration;
  final String gloss;
  final String? root;
  final String? lemma;

  const LessonWord({
    required this.position,
    this.wordId,
    required this.textUthmani,
    this.textImlaei,
    this.transliteration,
    required this.gloss,
    this.root,
    this.lemma,
  });

  factory LessonWord.fromJson(Map<String, dynamic> json) {
    return LessonWord(
      position: json['position'] as int,
      wordId: json['wordId'] as String?,
      textUthmani: json['textUthmani'] as String,
      textImlaei: json['textImlaei'] as String?,
      transliteration: json['transliteration'] as String?,
      gloss: json['gloss'] as String,
      root: json['root'] as String?,
      lemma: json['lemma'] as String?,
    );
  }
}

class LessonAyah {
  final String verseKey;
  final int surah;
  final int ayah;
  final String textUthmani;
  final String? textImlaei;
  final String translation;
  final String? audio;
  final List<LessonWord> words;

  const LessonAyah({
    required this.verseKey,
    required this.surah,
    required this.ayah,
    required this.textUthmani,
    this.textImlaei,
    required this.translation,
    this.audio,
    required this.words,
  });

  factory LessonAyah.fromJson(Map<String, dynamic> json) {
    return LessonAyah(
      verseKey: json['verseKey'] as String,
      surah: json['surah'] as int,
      ayah: json['ayah'] as int,
      textUthmani: json['textUthmani'] as String,
      textImlaei: json['textImlaei'] as String?,
      translation: json['translation'] as String,
      audio: json['audio'] as String?,
      words: (json['words'] as List<dynamic>)
          .map((e) => LessonWord.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}

class SpeakingPhrase {
  final String arabic;
  final String? transliteration;
  final String translation;
  final String? audio;

  const SpeakingPhrase({
    required this.arabic,
    this.transliteration,
    required this.translation,
    this.audio,
  });

  factory SpeakingPhrase.fromJson(Map<String, dynamic> json) {
    return SpeakingPhrase(
      arabic: json['arabic'] as String,
      transliteration: json['transliteration'] as String?,
      translation: json['translation'] as String,
      audio: json['audio'] as String?,
    );
  }
}

class DailyLesson {
  final int day;
  final String theme;
  final String title;
  final List<String> skillIds;
  final List<String> wordIds;
  final List<LessonAyah> ayahs;
  final List<String> traceWordIds;
  final String sentencePrompt;
  final String modelSentence;
  final List<SpeakingPhrase> speakingPhrases;
  final bool reviewed;

  const DailyLesson({
    required this.day,
    required this.theme,
    required this.title,
    required this.skillIds,
    required this.wordIds,
    required this.ayahs,
    required this.traceWordIds,
    required this.sentencePrompt,
    required this.modelSentence,
    required this.speakingPhrases,
    required this.reviewed,
  });

  factory DailyLesson.fromJson(Map<String, dynamic> json) {
    final writing = json['writing'] as Map<String, dynamic>? ?? {};
    final speaking = json['speaking'] as Map<String, dynamic>? ?? {};
    return DailyLesson(
      day: json['day'] as int,
      theme: json['theme'] as String,
      title: json['title'] as String? ?? 'Day ${json['day']}',
      skillIds: (json['skillIds'] as List<dynamic>).cast<String>(),
      wordIds: (json['wordIds'] as List<dynamic>).cast<String>(),
      ayahs: (json['ayahs'] as List<dynamic>)
          .map((e) => LessonAyah.fromJson(e as Map<String, dynamic>))
          .toList(),
      traceWordIds: (writing['traceWordIds'] as List<dynamic>? ?? [])
          .cast<String>(),
      sentencePrompt: writing['sentencePrompt'] as String? ?? '',
      modelSentence: writing['modelSentence'] as String? ?? '',
      speakingPhrases: (speaking['phrases'] as List<dynamic>? ?? [])
          .map((e) => SpeakingPhrase.fromJson(e as Map<String, dynamic>))
          .toList(),
      reviewed: json['reviewed'] as bool? ?? false,
    );
  }
}
