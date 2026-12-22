import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/providers.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final manifestAsync = ref.watch(manifestProvider);
    return Scaffold(
      body: manifestAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Text('Failed to load content: $e'),
          ),
        ),
        data: (manifest) {
          final plans = manifest.dailyPlans;
          return CustomScrollView(
            slivers: [
              SliverAppBar(
                expandedHeight: 260,
                pinned: true,
                backgroundColor: Theme.of(context).colorScheme.surface,
                flexibleSpace: FlexibleSpaceBar(
                  background: Container(
                    decoration: const BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [
                          Color(0xFF0F766E),
                          Color(0xFF134E4A),
                          Color(0xFFECFDF5),
                        ],
                        stops: [0.0, 0.55, 1.0],
                      ),
                    ),
                    child: SafeArea(
                      bottom: false,
                      child: Padding(
                        padding: const EdgeInsets.fromLTRB(20, 52, 20, 12),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Container(
                              padding: const EdgeInsets.symmetric(
                                horizontal: 10,
                                vertical: 6,
                              ),
                              decoration: BoxDecoration(
                                color: Colors.white.withValues(alpha: 0.16),
                                borderRadius: BorderRadius.circular(999),
                                border: Border.all(color: Colors.white24),
                              ),
                              child: const Text(
                                '40-DAY FOUNDATIONS TRACK',
                                style: TextStyle(
                                  color: Colors.white,
                                  fontSize: 11,
                                  fontWeight: FontWeight.w700,
                                  letterSpacing: 0.8,
                                ),
                              ),
                            ),
                            const SizedBox(height: 10),
                            const Text(
                              'Learn Quranic Arabic\nthrough ethics.',
                              style: TextStyle(
                                color: Colors.white,
                                fontSize: 28,
                                fontWeight: FontWeight.w800,
                                height: 1.15,
                              ),
                            ),
                            const SizedBox(height: 10),
                            Text(
                              '1,000 words • 8 modules • read, write, speak',
                              style: TextStyle(
                                color: Colors.white.withValues(alpha: 0.92),
                                fontSize: 14,
                              ),
                            ),
                            const SizedBox(height: 10),
                            _ProgressPill(loaded: plans.length, total: 40),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
                title: const Text('Quranic Arabic'),
              ),
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _InfoBanner(),
                      const SizedBox(height: 18),
                      Row(
                        children: [
                          Text(
                            'Your 40-day path',
                            style: Theme.of(context).textTheme.titleLarge
                                ?.copyWith(fontWeight: FontWeight.w800),
                          ),
                          const Spacer(),
                          Text(
                            '${plans.length}/40 ready',
                            style: Theme.of(context).textTheme.labelLarge
                                ?.copyWith(
                                  color: Theme.of(context).colorScheme.primary,
                                ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                    ],
                  ),
                ),
              ),
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(16, 0, 16, 24),
                sliver: SliverList.list(
                  children: [
                    ...plans.map(
                      (plan) => _DayCard(
                        day: plan.day,
                        theme: plan.theme,
                        subtitle:
                            '${plan.newWordCount} new words • ${plan.output}',
                        unlocked: true,
                        onTap: () => context.go('/lesson/${plan.day}'),
                      ),
                    ),
                    for (int d = plans.length + 1; d <= 40; d++)
                      _DayCard(
                        day: d,
                        theme: _themeForDay(d),
                        subtitle: 'Unlocks in sequence',
                        unlocked: false,
                        onTap: null,
                      ),
                  ],
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  static String _themeForDay(int day) {
    const themes = [
      'Speech ethics & truth',
      'Mercy & justice',
      'Patience & gratitude',
      'Humility & forgiveness',
      'Family & community',
      'Trust & responsibility',
      'Compassion & generosity',
      'Stewardship & accountability',
    ];
    final idx = ((day - 1) ~/ 5).clamp(0, themes.length - 1);
    return themes[idx];
  }
}

class _ProgressPill extends StatelessWidget {
  final int loaded;
  final int total;
  const _ProgressPill({required this.loaded, required this.total});
  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.white.withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.white24),
      ),
      child: Row(
        children: [
          Expanded(
            child: ClipRRect(
              borderRadius: BorderRadius.circular(999),
              child: LinearProgressIndicator(
                value: loaded / total,
                minHeight: 8,
                backgroundColor: Colors.white24,
                valueColor: const AlwaysStoppedAnimation<Color>(
                  Color(0xFFA7F3D0),
                ),
              ),
            ),
          ),
          const SizedBox(width: 12),
          Text(
            '$loaded / $total days',
            style: const TextStyle(
              color: Colors.white,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _InfoBanner extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFFECFDF5),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFFA7F3D0)),
      ),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Icon(Icons.auto_awesome, color: Color(0xFF0F766E)),
          const SizedBox(width: 10),
          Expanded(
            child: Text(
              'Foundations, not fluency: recognize 1,000 Quranic lemmas, read with harakat, write core words, and speak guided ethical phrases.',
              style: TextStyle(color: Colors.teal.shade900, height: 1.35),
            ),
          ),
        ],
      ),
    );
  }
}

class _DayCard extends StatelessWidget {
  final int day;
  final String theme;
  final String subtitle;
  final bool unlocked;
  final VoidCallback? onTap;
  const _DayCard({
    required this.day,
    required this.theme,
    required this.subtitle,
    required this.unlocked,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final color = unlocked
        ? Theme.of(context).colorScheme.primary
        : Colors.grey;
    return Opacity(
      opacity: unlocked ? 1 : 0.65,
      child: Card(
        child: InkWell(
          borderRadius: BorderRadius.circular(20),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Row(
              children: [
                Container(
                  width: 48,
                  height: 48,
                  decoration: BoxDecoration(
                    color: color.withValues(alpha: 0.12),
                    borderRadius: BorderRadius.circular(14),
                  ),
                  child: Center(
                    child: unlocked
                        ? Text(
                            '$day',
                            style: TextStyle(
                              color: color,
                              fontWeight: FontWeight.w800,
                              fontSize: 18,
                            ),
                          )
                        : Icon(Icons.lock_outline, color: color),
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Day $day · $theme',
                        style: const TextStyle(
                          fontWeight: FontWeight.w700,
                          fontSize: 15,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        subtitle,
                        style: TextStyle(
                          color: Colors.grey.shade700,
                          fontSize: 13,
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(width: 8),
                Icon(
                  unlocked ? Icons.arrow_forward_rounded : Icons.schedule,
                  color: color,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
