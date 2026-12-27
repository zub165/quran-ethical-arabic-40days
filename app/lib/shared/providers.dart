import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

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

final appSettingsProvider = ChangeNotifierProvider<AppSettings>((ref) {
  final settings = AppSettings();
  settings.load();
  return settings;
});

/// Selected Qari reciter id (Quran.com recitation id). Default: Mishari Alafasy (7).
final selectedReciterIdProvider = Provider<int>((ref) {
  return ref.watch(appSettingsProvider).reciterId;
});

class AppSettings extends ChangeNotifier {
  static const reciterKey = 'quran_arabic_40_reciter_id';

  int _reciterId = 7;
  bool _loaded = false;

  int get reciterId => _reciterId;
  bool get loaded => _loaded;

  Future<void> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final saved = prefs.getInt(reciterKey);
      if (saved != null && Reciter.curatedFor(saved) != null) {
        _reciterId = saved;
      }
    } catch (_) {
      _reciterId = 7;
    } finally {
      _loaded = true;
      notifyListeners();
    }
  }

  Future<void> setReciterId(int id) async {
    if (Reciter.curatedFor(id) == null) return;
    _reciterId = id;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setInt(reciterKey, id);
  }
}
