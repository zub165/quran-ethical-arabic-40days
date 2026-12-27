import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/providers.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final progress = ref.watch(progressProvider);
    return Scaffold(
      appBar: AppBar(
        title: const Text('Settings'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.go('/'),
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: ListTile(
              title: const Text('Days completed'),
              subtitle: Text('${progress.completedDays} of 40'),
            ),
          ),
          Card(
            child: ListTile(
              title: const Text('Study streak'),
              subtitle: Text('${progress.streak} day(s)'),
            ),
          ),
          Card(
            child: ListTile(
              title: const Text('Words remembered well'),
              subtitle: Text('${progress.wordsStrong} of ${progress.wordsRated} reviewed'),
            ),
          ),
          const SizedBox(height: 12),
          const Text(
            'How this course works',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
          ),
          const SizedBox(height: 8),
          const Text(
            'Each day has one ayah, 25 lemmas, a review, a writing drill, and three speaking phrases. All 40 days are open. Finish the four steps to mark a day complete. Content is marked unreviewed until a scholar signs off.',
          ),
          const SizedBox(height: 20),
          FilledButton.tonal(
            onPressed: () async {
              final ok = await showDialog<bool>(
                context: context,
                builder: (context) => AlertDialog(
                  title: const Text('Reset progress?'),
                  content: const Text(
                    'This clears completed days, ratings, and streak on this device.',
                  ),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context, false),
                      child: const Text('Cancel'),
                    ),
                    FilledButton(
                      onPressed: () => Navigator.pop(context, true),
                      child: const Text('Reset'),
                    ),
                  ],
                ),
              );
              if (ok == true) {
                await ref.read(progressServiceProvider).reset();
              }
            },
            child: const Text('Reset local progress'),
          ),
        ],
      ),
    );
  }
}
