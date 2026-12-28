import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../core/theme/app_theme.dart';
import '../l10n/app_localizations.dart';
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
  static const themeKey = 'app_color_theme';
  static const languageKey = 'app_language';

  int _reciterId = 7;
  String _themeId = 'light';
  String _languageCode = 'en';
  bool _loaded = false;

  int get reciterId => _reciterId;
  String get themeId => _themeId;
  String get languageCode => _languageCode;
  bool get loaded => _loaded;

  Future<void> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final saved = prefs.getInt(reciterKey);
      if (saved != null && Reciter.curatedFor(saved) != null) {
        _reciterId = saved;
      }
      final theme = prefs.getString(themeKey);
      if (theme != null && AppTheme.palettes.any((p) => p.id == theme)) {
        _themeId = theme;
      }
      final language = prefs.getString(languageKey);
      if (language != null &&
          AppLocalizations.supportedLocales.any(
            (locale) => locale.languageCode == language,
          )) {
        _languageCode = language;
      }
    } catch (_) {
      _reciterId = 7;
      _themeId = 'light';
      _languageCode = 'en';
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

  Future<void> setThemeId(String id) async {
    if (!AppTheme.palettes.any((p) => p.id == id)) return;
    _themeId = id;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(themeKey, id);
  }

  Future<void> setLanguageCode(String code) async {
    if (!AppLocalizations.supportedLocales.any(
      (locale) => locale.languageCode == code,
    )) {
      return;
    }
    _languageCode = code;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(languageKey, code);
  }

  Future<void> reset() async {
    _reciterId = 7;
    _themeId = 'light';
    _languageCode = 'en';
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(reciterKey);
    await prefs.remove(themeKey);
    await prefs.remove(languageKey);
  }
}
