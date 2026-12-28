import 'package:flutter/material.dart';

class AppPalette {
  final String id;
  final String label;
  final Color seed;
  final Color swatch;
  final Color surface;
  final bool isDark;

  const AppPalette({
    required this.id,
    required this.label,
    required this.seed,
    required this.swatch,
    required this.surface,
    this.isDark = false,
  });
}

class AppTheme {
  static const arabicFont = 'NotoNaskhArabic';

  static const palettes = <AppPalette>[
    AppPalette(
      id: 'light',
      label: 'Light',
      seed: Color(0xFF0F766E),
      swatch: Color(0xFF0F766E),
      surface: Color(0xFFF7FAF8),
    ),
    AppPalette(
      id: 'dark',
      label: 'Dark',
      seed: Color(0xFF2DD4BF),
      swatch: Color(0xFF134E4A),
      surface: Color(0xFF0B1F1C),
      isDark: true,
    ),
    AppPalette(
      id: 'desert',
      label: 'Desert',
      seed: Color(0xFFC2410C),
      swatch: Color(0xFFEA580C),
      surface: Color(0xFFFFF7ED),
    ),
    AppPalette(
      id: 'emerald',
      label: 'Emerald',
      seed: Color(0xFF047857),
      swatch: Color(0xFF10B981),
      surface: Color(0xFFECFDF5),
    ),
    AppPalette(
      id: 'azure',
      label: 'Azure',
      seed: Color(0xFF0369A1),
      swatch: Color(0xFF0EA5E9),
      surface: Color(0xFFF0F9FF),
    ),
    AppPalette(
      id: 'ramadan',
      label: 'Ramadan',
      seed: Color(0xFF6D28D9),
      swatch: Color(0xFF7C3AED),
      surface: Color(0xFFF5F3FF),
    ),
    AppPalette(
      id: 'night',
      label: 'Night',
      seed: Color(0xFF93C5FD),
      swatch: Color(0xFF1E3A8A),
      surface: Color(0xFF0B1220),
      isDark: true,
    ),
    AppPalette(
      id: 'calligraphy',
      label: 'Calligraphy',
      seed: Color(0xFF92400E),
      swatch: Color(0xFFB45309),
      surface: Color(0xFFFFFBEB),
    ),
  ];

  static AppPalette paletteById(String id) {
    return palettes.firstWhere(
      (p) => p.id == id,
      orElse: () => palettes.first,
    );
  }

  static ThemeData light() => fromPalette(palettes.first);

  static ThemeData fromPalette(AppPalette palette) {
    final brightness = palette.isDark ? Brightness.dark : Brightness.light;
    final base = ThemeData(
      colorScheme: ColorScheme.fromSeed(
        seedColor: palette.seed,
        brightness: brightness,
        surface: palette.surface,
      ),
      useMaterial3: true,
      scaffoldBackgroundColor: palette.surface,
    );
    final cardColor = palette.isDark ? const Color(0xFF132825) : Colors.white;
    final border = palette.isDark ? Colors.white12 : Colors.grey.shade200;
    return base.copyWith(
      appBarTheme: const AppBarTheme(
        centerTitle: false,
        backgroundColor: Colors.transparent,
        surfaceTintColor: Colors.transparent,
        elevation: 0,
      ),
      cardTheme: CardThemeData(
        elevation: 0,
        margin: const EdgeInsets.symmetric(horizontal: 0, vertical: 8),
        color: cardColor,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(color: border),
        ),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(14),
          ),
        ),
      ),
      chipTheme: base.chipTheme.copyWith(
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
    );
  }

  static TextStyle arabicDisplay({
    double size = 30,
    FontWeight weight = FontWeight.w400,
    Color? color,
  }) {
    return TextStyle(
      fontFamily: arabicFont,
      fontSize: size,
      height: 1.9,
      fontWeight: weight,
      color: color,
      fontFamilyFallback: const ['Amiri', 'Scheherazade New', 'Arial'],
    );
  }
}
