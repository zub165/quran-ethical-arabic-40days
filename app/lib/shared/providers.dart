import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'services/content_service.dart';
import 'services/progress_service.dart';
import 'services/quran_audio_service.dart';

final contentServiceProvider = Provider<ContentService>(
  (ref) => ContentService(),
);
final progressServiceProvider = ChangeNotifierProvider<ProgressService>((ref) {
  final service = ProgressService();
  service.load();
  return service;
});
final progressProvider = Provider<LearnerProgress>((ref) {
  return ref.watch(progressServiceProvider).state;
});
final manifestProvider = FutureProvider(
  (ref) => ref.watch(contentServiceProvider).loadManifest(),
);
final quranAudioServiceProvider = Provider<QuranAudioService>(
  (ref) => QuranAudioService(),
);
final recitersProvider = FutureProvider<List<Reciter>>(
  (ref) => ref.watch(quranAudioServiceProvider).fetchReciters(),
);

/// Selected Qari reciter id (Quran.com recitation id). Default: Mishari Alafasy (7).
final selectedReciterIdProvider = StateProvider<int>((ref) => 7);
