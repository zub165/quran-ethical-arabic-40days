import 'package:go_router/go_router.dart';

import '../../features/home/home_screen.dart';
import '../../features/lesson/lesson_screen.dart';
import '../../features/review/review_screen.dart';
import '../../features/settings/settings_screen.dart';
import '../../features/speaking/speaking_screen.dart';
import '../../features/writing/writing_screen.dart';

GoRouter buildRouter() {
  return GoRouter(
    initialLocation: '/',
    routes: [
      GoRoute(path: '/', builder: (context, state) => const HomeScreen()),
      GoRoute(
        path: '/settings',
        builder: (context, state) => const SettingsScreen(),
      ),
      GoRoute(
        path: '/lesson/:day',
        builder: (context, state) {
          final day = int.tryParse(state.pathParameters['day'] ?? '1') ?? 1;
          return LessonScreen(day: day);
        },
      ),
      GoRoute(
        path: '/review/:day',
        builder: (context, state) {
          final day = int.tryParse(state.pathParameters['day'] ?? '1') ?? 1;
          return ReviewScreen(day: day);
        },
      ),
      GoRoute(
        path: '/writing/:day',
        builder: (context, state) {
          final day = int.tryParse(state.pathParameters['day'] ?? '1') ?? 1;
          return WritingScreen(day: day);
        },
      ),
      GoRoute(
        path: '/speaking/:day',
        builder: (context, state) {
          final day = int.tryParse(state.pathParameters['day'] ?? '1') ?? 1;
          return SpeakingScreen(day: day);
        },
      ),
    ],
  );
}
