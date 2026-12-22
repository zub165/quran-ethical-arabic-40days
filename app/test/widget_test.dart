import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'package:quran_ethical_arabic/main.dart';

void main() {
  testWidgets('App renders home screen', (WidgetTester tester) async {
    await tester.pumpWidget(const ProviderScope(child: QuranEthicalApp()));
    await tester.pump();
    expect(find.text('Quranic Arabic in 40 Days'), findsOneWidget);
  });
}
