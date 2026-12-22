import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import '../models/lesson.dart';
import '../models/manifest.dart';
import '../models/word_entry.dart';

/// Loads versioned curriculum content.
///
/// MVP: bundled assets. Production: swap to remote manifest fetch + local cache
/// (Drift) behind the same interface.
class ContentService {
  CurriculumManifest? _manifest;
  final Map<int, DailyLesson> _lessonCache = {};
  final Map<String, WordEntry> _wordIndex = {};

  Future<CurriculumManifest> loadManifest() async {
    if (_manifest != null) return _manifest!;
    final raw = await rootBundle.loadString('assets/content/manifest.json');
    _manifest = CurriculumManifest.fromJson(
      json.decode(raw) as Map<String, dynamic>,
    );
    return _manifest!;
  }

  Future<List<WordEntry>> loadPackWords(String packId) async {
    // MVP maps pack id to bundled asset path. Remote version would use pack.url.
    final path = 'assets/content/packs/day1/words.json';
    final raw = await rootBundle.loadString(path);
    final list = (json.decode(raw) as List<dynamic>)
        .map((e) => WordEntry.fromJson(e as Map<String, dynamic>))
        .toList();
    for (final w in list) {
      _wordIndex[w.id] = w;
    }
    return list;
  }

  Future<DailyLesson> loadLesson(int day) async {
    if (_lessonCache.containsKey(day)) return _lessonCache[day]!;
    final path = 'assets/content/packs/day1/lesson_day$day.json';
    final raw = await rootBundle.loadString(path);
    final lesson = DailyLesson.fromJson(
      json.decode(raw) as Map<String, dynamic>,
    );
    _lessonCache[day] = lesson;
    // Ensure words are indexed.
    if (_wordIndex.isEmpty) {
      await loadPackWords('day1-speech-truth-v1');
    }
    return lesson;
  }

  WordEntry? wordById(String id) => _wordIndex[id];

  List<WordEntry> wordsForLesson(DailyLesson lesson) {
    return lesson.wordIds
        .map((id) => _wordIndex[id])
        .whereType<WordEntry>()
        .toList();
  }

  Future<
    ({CurriculumManifest manifest, DailyLesson lesson, List<WordEntry> words})
  >
  loadDay(int day) async {
    final manifest = await loadManifest();
    final words = await loadPackWords('day1-speech-truth-v1');
    final lesson = await loadLesson(day);
    // Ensure index is complete.
    for (final w in words) {
      _wordIndex[w.id] = w;
    }
    return (manifest: manifest, lesson: lesson, words: wordsForLesson(lesson));
  }
}
