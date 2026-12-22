import 'package:flutter/material.dart';

class AppTheme {
  static const _seed = Color(0xFF1F6F5C);
  static const arabicFont =
      'NotoNaskhArabic'; // fallback to system if not bundled

  static ThemeData light() {
    final base = ThemeData(
      colorScheme: ColorScheme.fromSeed(
        seedColor: _seed,
        brightness: Brightness.light,
      ),
      useMaterial3: true,
    );
    return base.copyWith(
      appBarTheme: const AppBarTheme(centerTitle: false),
      cardTheme: const CardThemeData(
        margin: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      ),
      textTheme: base.textTheme.apply(bodyColor: const Color(0xFF1A1A1A)),
    );
  }

  static TextStyle arabicDisplay({
    double size = 30,
    FontWeight weight = FontWeight.w400,
  }) {
    return TextStyle(
      fontFamily: arabicFont,
      fontSize: size,
      height: 1.9,
      fontWeight: weight,
      fontFamilyFallback: const ['Amiri', 'Scheherazade New', 'Arial'],
    );
  }
}
