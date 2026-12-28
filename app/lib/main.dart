import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'core/routing/app_router.dart';
import 'core/theme/app_theme.dart';
import 'l10n/app_localizations.dart';
import 'shared/providers.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarIconBrightness: Brightness.dark,
      statusBarBrightness: Brightness.light,
      systemNavigationBarIconBrightness: Brightness.dark,
      systemNavigationBarContrastEnforced: false,
    ),
  );
  runApp(const ProviderScope(child: QuranEthicalApp()));
}

class QuranEthicalApp extends ConsumerWidget {
  const QuranEthicalApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final settings = ref.watch(appSettingsProvider);
    final palette = AppTheme.paletteById(settings.themeId);
    final router = buildRouter();
    return MaterialApp.router(
      title: 'Quranic Arabic in 40 Days',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.fromPalette(palette),
      darkTheme: AppTheme.fromPalette(
        palette.isDark ? palette : AppTheme.paletteById('dark'),
      ),
      themeMode: palette.isDark ? ThemeMode.dark : ThemeMode.light,
      locale: Locale(settings.languageCode),
      routerConfig: router,
      localizationsDelegates: AppLocalizations.delegates,
      supportedLocales: AppLocalizations.supportedLocales,
    );
  }
}
