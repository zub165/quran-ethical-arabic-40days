import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

class DayProgress {
  final bool lesson;
  final bool review;
  final bool writing;
  final bool speaking;

  const DayProgress({
    this.lesson = false,
    this.review = false,
    this.writing = false,
    this.speaking = false,
  });

  bool get complete => lesson && review && writing && speaking;

  int get stepsDone =>
      (lesson ? 1 : 0) +
      (review ? 1 : 0) +
      (writing ? 1 : 0) +
      (speaking ? 1 : 0);

  DayProgress copyWith({
    bool? lesson,
    bool? review,
    bool? writing,
    bool? speaking,
  }) {
    return DayProgress(
      lesson: lesson ?? this.lesson,
      review: review ?? this.review,
      writing: writing ?? this.writing,
      speaking: speaking ?? this.speaking,
    );
  }

  Map<String, dynamic> toJson() => {
    'lesson': lesson,
    'review': review,
    'writing': writing,
    'speaking': speaking,
  };

  factory DayProgress.fromJson(Map<String, dynamic> json) => DayProgress(
    lesson: json['lesson'] as bool? ?? false,
    review: json['review'] as bool? ?? false,
    writing: json['writing'] as bool? ?? false,
    speaking: json['speaking'] as bool? ?? false,
  );
}

class LearnerProgress {
  final Map<int, DayProgress> days;
  final Map<String, int> ratings;
  final int streak;
  final String? lastStudyDate;

  const LearnerProgress({
    this.days = const {},
    this.ratings = const {},
    this.streak = 0,
    this.lastStudyDate,
  });

  DayProgress forDay(int day) => days[day] ?? const DayProgress();

  bool isUnlocked(int day) {
    // All 40 bundled lessons are available. Progress still tracks completion.
    return day >= 1 && day <= 40;
  }

  int get completedDays =>
      days.values.where((d) => d.complete).length;

  int get currentDay {
    for (var d = 1; d <= 40; d++) {
      if (!forDay(d).complete) return d;
    }
    return 40;
  }

  int get wordsRated => ratings.length;

  int get wordsStrong => ratings.values.where((v) => v >= 3).length;

  List<String> weakWordIds() => ratings.entries
      .where((e) => e.value <= 2)
      .map((e) => e.key)
      .toList();

  LearnerProgress copyWith({
    Map<int, DayProgress>? days,
    Map<String, int>? ratings,
    int? streak,
    String? lastStudyDate,
  }) {
    return LearnerProgress(
      days: days ?? this.days,
      ratings: ratings ?? this.ratings,
      streak: streak ?? this.streak,
      lastStudyDate: lastStudyDate ?? this.lastStudyDate,
    );
  }

  Map<String, dynamic> toJson() => {
    'days': days.map((k, v) => MapEntry('$k', v.toJson())),
    'ratings': ratings,
    'streak': streak,
    'lastStudyDate': lastStudyDate,
  };

  factory LearnerProgress.fromJson(Map<String, dynamic> json) {
    final rawDays = json['days'] as Map<String, dynamic>? ?? {};
    final rawRatings = json['ratings'] as Map<String, dynamic>? ?? {};
    return LearnerProgress(
      days: rawDays.map(
        (k, v) => MapEntry(int.parse(k), DayProgress.fromJson(v as Map<String, dynamic>)),
      ),
      ratings: rawRatings.map((k, v) => MapEntry(k, (v as num).toInt())),
      streak: json['streak'] as int? ?? 0,
      lastStudyDate: json['lastStudyDate'] as String?,
    );
  }
}

class ProgressService extends ChangeNotifier {
  static const _key = 'quran_arabic_40_progress_v1';

  LearnerProgress _state = const LearnerProgress();
  bool _loaded = false;

  LearnerProgress get state => _state;
  bool get loaded => _loaded;

  Future<void> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString(_key);
      if (raw != null && raw.isNotEmpty) {
        _state = LearnerProgress.fromJson(
          jsonDecode(raw) as Map<String, dynamic>,
        );
      }
    } catch (_) {
      _state = const LearnerProgress();
    } finally {
      _loaded = true;
      notifyListeners();
    }
  }

  Future<void> _save() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_key, jsonEncode(_state.toJson()));
    notifyListeners();
  }

  String _today() {
    final now = DateTime.now();
    return '${now.year.toString().padLeft(4, '0')}-'
        '${now.month.toString().padLeft(2, '0')}-'
        '${now.day.toString().padLeft(2, '0')}';
  }

  Future<void> _touchStreak() async {
    final today = _today();
    if (_state.lastStudyDate == today) return;
    var streak = 1;
    if (_state.lastStudyDate != null) {
      final last = DateTime.tryParse(_state.lastStudyDate!);
      if (last != null) {
        final diff = DateTime.now().difference(last).inDays;
        streak = diff == 1 ? _state.streak + 1 : 1;
      }
    }
    _state = _state.copyWith(streak: streak, lastStudyDate: today);
  }

  Future<void> markStep(int day, {bool? lesson, bool? review, bool? writing, bool? speaking}) async {
    await _touchStreak();
    final current = _state.forDay(day).copyWith(
      lesson: lesson,
      review: review,
      writing: writing,
      speaking: speaking,
    );
    final days = Map<int, DayProgress>.from(_state.days)..[day] = current;
    _state = _state.copyWith(days: days);
    await _save();
  }

  Future<void> saveRatings(Map<String, int> ratings) async {
    await _touchStreak();
    final merged = Map<String, int>.from(_state.ratings)..addAll(ratings);
    _state = _state.copyWith(ratings: merged);
    await _save();
  }

  Future<void> reset() async {
    _state = const LearnerProgress();
    await _save();
  }
}
