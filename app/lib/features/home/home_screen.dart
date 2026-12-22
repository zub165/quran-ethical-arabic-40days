import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/services/content_service.dart';

final contentServiceProvider = Provider<ContentService>(
  (ref) => ContentService(),
);
final manifestProvider = FutureProvider(
  (ref) => ref.watch(contentServiceProvider).loadManifest(),
);

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final manifestAsync = ref.watch(manifestProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Quranic Arabic in 40 Days')),
      body: manifestAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, st) => Center(child: Text('Failed to load content: $e')),
        data: (manifest) {
          final plans = manifest.dailyPlans;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              _HeroCard(
                totalDays: 40,
                loadedDays: plans.length,
                version: manifest.version,
              ),
              const SizedBox(height: 16),
              Text(
                'Your 40-day path',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              const Text(
                'Foundations: recognize 1000 Quranic lemmas, read with harakat, '
                'write core words, and speak guided ethical phrases in fusha. '
                'This is a foundations track, not fluency in 40 days.',
              ),
              const SizedBox(height: 16),
              ...plans.map(
                (plan) => Card(
                  child: ListTile(
                    leading: CircleAvatar(child: Text('${plan.day}')),
                    title: Text('Day ${plan.day}: ${plan.theme}'),
                    subtitle: Text(
                      '${plan.newWordCount} new words • ${plan.output}',
                    ),
                    trailing: const Icon(Icons.chevron_right),
                    onTap: () => context.go('/lesson/${plan.day}'),
                  ),
                ),
              ),
              if (plans.length < 40)
                Card(
                  child: ListTile(
                    leading: const CircleAvatar(
                      child: Icon(Icons.lock_outline),
                    ),
                    title: const Text('Days ${2}–40 coming next'),
                    subtitle: const Text(
                      'Vertical slice includes Day 1. Remaining days load from the same manifest format.',
                    ),
                  ),
                ),
            ],
          );
        },
      ),
    );
  }
}

class _HeroCard extends StatelessWidget {
  final int totalDays;
  final int loadedDays;
  final String version;
  const _HeroCard({
    required this.totalDays,
    required this.loadedDays,
    required this.version,
  });

  @override
  Widget build(BuildContext context) {
    final progress = loadedDays / totalDays;
    return Card(
      color: Theme.of(context).colorScheme.primaryContainer,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Ethics through Quranic Arabic',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            const Text(
              '1,000 words • 8 ethics modules • reading, writing, speaking',
            ),
            const SizedBox(height: 16),
            LinearProgressIndicator(value: progress),
            const SizedBox(height: 8),
            Text('$loadedDays of $totalDays days available • content $version'),
          ],
        ),
      ),
    );
  }
}
