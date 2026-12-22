import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/main.dart';

void main() {
  testWidgets('Home shows the learning path', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: QuranEthicalApp()));
    await tester.pump();
    expect(find.text('Quranic Arabic'), findsWidgets);
    expect(find.text('Your 40-day path'), findsOneWidget);
  });
}
