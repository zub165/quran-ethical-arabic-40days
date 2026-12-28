import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/main.dart';
import 'package:quran_ethical_arabic/shared/providers.dart';
import 'package:quran_ethical_arabic/shared/services/quran_audio_service.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  Future<void> pumpApp(WidgetTester tester, {List<Override> overrides = const []}) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: overrides,
        child: const QuranEthicalApp(),
      ),
    );
    await tester.pump();
    for (var i = 0; i < 20; i++) {
      await tester.pump(const Duration(milliseconds: 100));
      if (find.byTooltip('Settings').evaluate().isNotEmpty) return;
    }
  }

  testWidgets('Home shows the learning path', (tester) async {
    await pumpApp(tester);
    expect(find.text('Quranic Arabic'), findsWidgets);
    expect(find.text('How to learn each day'), findsOneWidget);
    expect(find.text('Your 40-day path'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('Day 1 · Straight and truthful speech'),
      300,
    );
    expect(find.text('Day 1 · Straight and truthful speech'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.textContaining('Day 2 ·'),
      300,
    );
    expect(find.textContaining('Day 2 ·'), findsOneWidget);
    expect(find.textContaining('Finish Day'), findsNothing);
  });

  testWidgets('Settings holds Qari, themes, languages, and legal links', (tester) async {
    tester.view.physicalSize = const Size(800, 2800);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);
    await pumpApp(
      tester,
      overrides: [
        recitersProvider.overrideWith(
          (ref) async => QuranAudioService.curatedReciters,
        ),
      ],
    );
    await tester.tap(find.byTooltip('Settings'));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 400));
    expect(find.text('Settings'), findsWidgets);
    expect(find.text('Qari (reciter)'), findsOneWidget);
    expect(find.text('Select a theme'), findsOneWidget);
    expect(find.text('Light'), findsOneWidget);
    expect(find.text('Calligraphy'), findsOneWidget);
    expect(find.text('Select a language'), findsOneWidget);
    expect(find.text('English'), findsOneWidget);
    expect(find.text('العربية'), findsOneWidget);
    expect(find.text('Privacy policy'), findsOneWidget);
    expect(find.text('Support'), findsOneWidget);
    expect(find.text('Delete local data'), findsWidgets);
    expect(find.byType(CircularProgressIndicator), findsNothing);
  });
}
