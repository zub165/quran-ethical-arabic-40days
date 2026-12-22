class WordEntry {
  final String id;
  final String lemma;
  final String? lemmaImlaei;
  final String root;
  final String pattern;
  final String pos;
  final String ethicsTheme;
  final int frequencyRank;
  final List<String> quranRefs;
  final String gloss;
  final String simpleMeaning;
  final String? note;
  final String? audio;
  final String? writingModel;
  final String? speakPrompt;
  final String? exampleSentence;
  final String? exampleSentenceTranslit;
  final String? exampleSentenceGloss;
  final String productionTier;
  final bool reviewed;

  const WordEntry({
    required this.id,
    required this.lemma,
    this.lemmaImlaei,
    required this.root,
    required this.pattern,
    required this.pos,
    required this.ethicsTheme,
    required this.frequencyRank,
    required this.quranRefs,
    required this.gloss,
    required this.simpleMeaning,
    this.note,
    this.audio,
    this.writingModel,
    this.speakPrompt,
    this.exampleSentence,
    this.exampleSentenceTranslit,
    this.exampleSentenceGloss,
    this.productionTier = 'recognition',
    this.reviewed = false,
  });

  factory WordEntry.fromJson(Map<String, dynamic> json) {
    return WordEntry(
      id: json['id'] as String,
      lemma: json['lemma'] as String,
      lemmaImlaei: json['lemmaImlaei'] as String?,
      root: json['root'] as String,
      pattern: json['pattern'] as String,
      pos: json['pos'] as String,
      ethicsTheme: json['ethicsTheme'] as String,
      frequencyRank: json['frequencyRank'] as int,
      quranRefs: (json['quranRefs'] as List<dynamic>? ?? []).cast<String>(),
      gloss: json['gloss'] as String,
      simpleMeaning: json['simpleMeaning'] as String,
      note: json['note'] as String?,
      audio: json['audio'] as String?,
      writingModel: json['writingModel'] as String?,
      speakPrompt: json['speakPrompt'] as String?,
      exampleSentence: json['exampleSentence'] as String?,
      exampleSentenceTranslit: json['exampleSentenceTranslit'] as String?,
      exampleSentenceGloss: json['exampleSentenceGloss'] as String?,
      productionTier: json['productionTier'] as String? ?? 'recognition',
      reviewed: json['reviewed'] as bool? ?? false,
    );
  }
}
