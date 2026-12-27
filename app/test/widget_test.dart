import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/main.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  testWidgets('Home shows the learning path', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: QuranEthicalApp()));
    await tester.pumpAndSettle();
    expect(find.text('Quranic Arabic'), findsWidgets);
    expect(find.text('How to learn each day'), findsOneWidget);
    expect(find.text('Your 40-day path'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.text('Day 1 · Speech ethics and truth'),
      300,
    );
    expect(find.text('Day 1 · Speech ethics and truth'), findsOneWidget);
    await tester.scrollUntilVisible(
      find.textContaining('Day 2 ·'),
      300,
    );
    expect(find.textContaining('Day 2 ·'), findsOneWidget);
    expect(find.textContaining('Finish Day'), findsNothing);
  });
}
