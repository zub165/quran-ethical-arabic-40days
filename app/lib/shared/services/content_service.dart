import 'dart:convert';

import 'package:flutter/services.dart';

import '../models/lesson.dart';
import '../models/manifest.dart';
import '../models/word_entry.dart';

/// Loads bundled curriculum packs listed in the manifest.
/// Pack URLs currently identify asset directories.
class ContentService {
  final AssetBundle _bundle;
  ContentService({AssetBundle? bundle}) : _bundle = bundle ?? rootBundle;

  CurriculumManifest? _manifest;
  final Map<int, DailyLesson> _lessonCache = {};
  final Map<String, List<WordEntry>> _packCache = {};
  final Map<String, WordEntry> _wordIndex = {};

  Future<CurriculumManifest> loadManifest() async {
    if (_manifest != null) return _manifest!;
    final raw = await _bundle.loadString('assets/content/manifest.json');
    return _manifest = CurriculumManifest.fromJson(
      jsonDecode(raw) as Map<String, dynamic>,
    );
  }

  Future<CurriculumPack> _packForDay(int day) async {
    final manifest = await loadManifest();
    for (final pack in manifest.packs) {
      if (pack.days.contains(day)) return pack;
    }
    // Older manifests with one pack can still be read.
    if (manifest.packs.length == 1 &&
        manifest.packs.first.days.isEmpty &&
        manifest.dailyPlans.any((plan) => plan.day == day)) {
      return manifest.packs.first;
    }
    throw StateError('No content pack for day $day');
  }

  Future<List<WordEntry>> loadPackWords(String packId) async {
    if (_packCache.containsKey(packId)) return _packCache[packId]!;
    final manifest = await loadManifest();
    final pack = manifest.packs.firstWhere(
      (p) => p.id == packId,
      orElse: () => throw StateError('Unknown content pack $packId'),
    );
    final raw = await _bundle.loadString(
      'assets/content/${pack.directory}words.json',
    );
    final words = (jsonDecode(raw) as List<dynamic>)
        .map((e) => WordEntry.fromJson(e as Map<String, dynamic>))
        .toList();
    for (final word in words) {
      _wordIndex[word.id] = word;
    }
    return _packCache[packId] = List.unmodifiable(words);
  }

  Future<DailyLesson> loadLesson(int day) async {
    if (_lessonCache.containsKey(day)) return _lessonCache[day]!;
    final pack = await _packForDay(day);
    final raw = await _bundle.loadString(
      'assets/content/${pack.directory}lesson_day$day.json',
    );
    final lesson = DailyLesson.fromJson(
      jsonDecode(raw) as Map<String, dynamic>,
    );
    if (lesson.day != day) throw StateError('Lesson day does not match $day');
    await loadPackWords(pack.id);
    final missing = lesson.wordIds.where((id) => !_wordIndex.containsKey(id));
    if (missing.isNotEmpty) {
      throw StateError('Missing words: ${missing.join(', ')}');
    }
    return _lessonCache[day] = lesson;
  }

  WordEntry? wordById(String id) => _wordIndex[id];

  Future<void> ensureAllWordsLoaded() async {
    final manifest = await loadManifest();
    for (final pack in manifest.packs) {
      await loadPackWords(pack.id);
    }
  }

  Future<List<WordEntry>> loadReviewWords(
    int day, {
    List<String> weakIds = const [],
  }) async {
    await ensureAllWordsLoaded();
    final lesson = await loadLesson(day);
    final today = wordsForLesson(lesson);
    final seen = today.map((w) => w.id).toSet();
    final review = <WordEntry>[...today];
    for (final id in weakIds) {
      if (seen.contains(id)) continue;
      final word = _wordIndex[id];
      if (word != null) {
        review.add(word);
        seen.add(id);
      }
    }
    return review;
  }

  List<WordEntry> wordsForLesson(DailyLesson lesson) => lesson.wordIds
      .map((id) => _wordIndex[id])
      .whereType<WordEntry>()
      .toList();

  Future<
    ({CurriculumManifest manifest, DailyLesson lesson, List<WordEntry> words})
  >
  loadDay(int day) async {
    final manifest = await loadManifest();
    final lesson = await loadLesson(day);
    return (manifest: manifest, lesson: lesson, words: wordsForLesson(lesson));
  }
}
