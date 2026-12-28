import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/shared/services/content_service.dart';
import 'package:quran_ethical_arabic/shared/services/progress_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('manifest includes 40 daily plans and 1000 words', () async {
    final service = ContentService();
    final manifest = await service.loadManifest();
    expect(manifest.dailyPlans.length, 40);
    await service.ensureAllWordsLoaded();
    var count = 0;
    for (final plan in manifest.dailyPlans) {
      final lesson = await service.loadLesson(plan.day);
      expect(lesson.wordIds.length, 25);
      expect(lesson.ayahs, isNotEmpty);
      expect(lesson.speakingPhrases.length, greaterThanOrEqualTo(3));
      count += lesson.wordIds.length;
    }
    expect(count, 1000);
    expect(manifest.dailyPlans.first.theme, 'Straight and truthful speech');
    expect(manifest.dailyPlans[1].theme, 'Truth against falsehood');
    final lemmas = <String>{};
    await service.ensureAllWordsLoaded();
    for (final plan in manifest.dailyPlans) {
      final lesson = await service.loadLesson(plan.day);
      for (final id in lesson.wordIds) {
        expect(id.startsWith('w_pad_'), isFalse);
        final word = service.wordById(id);
        expect(word, isNotNull);
        lemmas.add((word!.lemmaImlaei ?? word.lemma).replaceAll(RegExp(r'[\u064B-\u065F]'), ''));
      }
    }
    expect(lemmas.length, greaterThanOrEqualTo(900));
  });

  test('all 40 days are open and progress tracks completion', () {
    const fresh = LearnerProgress();
    expect(fresh.isUnlocked(1), isTrue);
    expect(fresh.isUnlocked(2), isTrue);
    expect(fresh.isUnlocked(40), isTrue);
    expect(fresh.isUnlocked(41), isFalse);

    final afterDay1 = LearnerProgress(
      days: {
        1: const DayProgress(
          lesson: true,
          review: true,
          writing: true,
          speaking: true,
        ),
      },
    );
    expect(afterDay1.completedDays, 1);
    expect(afterDay1.currentDay, 2);
  });
}
