class SkillDef {
  final String id;
  final String title;
  final String? description;
  final List<String> prerequisites;
  final String masteryType;
  final double masteryTarget;

  const SkillDef({
    required this.id,
    required this.title,
    this.description,
    required this.prerequisites,
    required this.masteryType,
    required this.masteryTarget,
  });

  factory SkillDef.fromJson(Map<String, dynamic> json) {
    final mastery = json['mastery'] as Map<String, dynamic>? ?? {};
    return SkillDef(
      id: json['id'] as String,
      title: json['title'] as String,
      description: json['description'] as String?,
      prerequisites: (json['prerequisites'] as List<dynamic>? ?? [])
          .cast<String>(),
      masteryType: mastery['type'] as String? ?? 'accuracy',
      masteryTarget: (mastery['target'] as num? ?? 0.8).toDouble(),
    );
  }
}

class DailyPlan {
  final int day;
  final String theme;
  final List<String> skillIds;
  final List<String> wordIds;
  final List<String> ayahRefs;
  final String output;
  final int newWordCount;
  final int reviewTarget;

  const DailyPlan({
    required this.day,
    required this.theme,
    required this.skillIds,
    required this.wordIds,
    required this.ayahRefs,
    required this.output,
    required this.newWordCount,
    required this.reviewTarget,
  });

  factory DailyPlan.fromJson(Map<String, dynamic> json) {
    return DailyPlan(
      day: json['day'] as int,
      theme: json['theme'] as String,
      skillIds: (json['skillIds'] as List<dynamic>).cast<String>(),
      wordIds: (json['wordIds'] as List<dynamic>).cast<String>(),
      ayahRefs: (json['ayahRefs'] as List<dynamic>? ?? []).cast<String>(),
      output: json['output'] as String? ?? '',
      newWordCount: json['newWordCount'] as int? ?? 25,
      reviewTarget: json['reviewTarget'] as int? ?? 0,
    );
  }
}

class CurriculumPack {
  final String id;
  final String url;
  final List<int> days;

  const CurriculumPack({
    required this.id,
    required this.url,
    required this.days,
  });

  factory CurriculumPack.fromJson(Map<String, dynamic> json) => CurriculumPack(
    id: json['id'] as String,
    url: json['url'] as String,
    days: (json['days'] as List<dynamic>? ?? []).cast<int>(),
  );

  String get directory => url.substring(0, url.lastIndexOf('/') + 1);
}

class CurriculumManifest {
  final String version;
  final String generatedAt;
  final List<SkillDef> skills;
  final List<DailyPlan> dailyPlans;
  final List<CurriculumPack> packs;

  const CurriculumManifest({
    required this.version,
    required this.generatedAt,
    required this.skills,
    required this.dailyPlans,
    this.packs = const [],
  });

  factory CurriculumManifest.fromJson(Map<String, dynamic> json) {
    return CurriculumManifest(
      packs: (json['packs'] as List<dynamic>? ?? [])
          .map((e) => CurriculumPack.fromJson(e as Map<String, dynamic>))
          .toList(),
      version: json['version'] as String,
      generatedAt: json['generatedAt'] as String,
      skills: (json['skills'] as List<dynamic>)
          .map((e) => SkillDef.fromJson(e as Map<String, dynamic>))
          .toList(),
      dailyPlans: (json['dailyPlans'] as List<dynamic>)
          .map((e) => DailyPlan.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
