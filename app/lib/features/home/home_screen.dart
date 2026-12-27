import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/providers.dart';
import '../../shared/services/progress_service.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final manifestAsync = ref.watch(manifestProvider);
    final progress = ref.watch(progressProvider);
    final progressLoaded = ref.watch(progressServiceProvider).loaded;

    return Scaffold(
      body: manifestAsync.when(
        loading: () => const _HomeSkeleton(),
        error: (e, _) => Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Text('Failed to load content: $e'),
          ),
        ),
        data: (manifest) {
          final plans = manifest.dailyPlans;
          final today = progress.currentDay;
          final todayPlan = plans.firstWhere(
            (p) => p.day == today,
            orElse: () => plans.first,
          );
          return CustomScrollView(
            slivers: [
              SliverAppBar(
                expandedHeight: 280,
                pinned: true,
                backgroundColor: Theme.of(context).colorScheme.surface,
                actions: [
                  IconButton(
                    tooltip: 'Settings',
                    onPressed: () => context.go('/settings'),
                    icon: const Icon(Icons.settings_outlined),
                  ),
                ],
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
                              'Learn Quranic Arabic\nin 40 days.',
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
                            _ProgressPill(
                              loaded: progress.completedDays,
                              total: 40,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
                title: const Text('Quranic Arabic'),
              ),
              if (!progressLoaded)
                const SliverToBoxAdapter(
                  child: LinearProgressIndicator(minHeight: 3),
                ),
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const _InfoBanner(),
                      const SizedBox(height: 14),
                      _TodayCard(
                        day: today,
                        theme: todayPlan.theme,
                        progress: progress.forDay(today),
                        onStart: () => context.go('/lesson/$today'),
                      ),
                      const SizedBox(height: 14),
                      const _HowToLearn(),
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
                            '${progress.completedDays}/40 done',
                            style: Theme.of(context).textTheme.labelLarge
                                ?.copyWith(
                                  color: Theme.of(context).colorScheme.primary,
                                ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'Streak ${progress.streak} day${progress.streak == 1 ? '' : 's'} • ${progress.wordsStrong} words remembered well',
                        style: TextStyle(color: Colors.grey.shade700),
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
                    ...plans.map((plan) {
                      final unlocked = progress.isUnlocked(plan.day);
                      final dayProgress = progress.forDay(plan.day);
                      return _DayCard(
                        day: plan.day,
                        theme: plan.theme,
                        subtitle: dayProgress.complete
                            ? 'Complete • ${plan.newWordCount} words'
                            : '${plan.newWordCount} new words • ${dayProgress.stepsDone}/4 steps',
                        unlocked: unlocked,
                        complete: dayProgress.complete,
                        onTap: unlocked
                            ? () => context.go('/lesson/${plan.day}')
                            : null,
                      );
                    }),
                  ],
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _HomeSkeleton extends StatelessWidget {
  const _HomeSkeleton();

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Quranic Arabic'),
        actions: [
          IconButton(
            tooltip: 'Settings',
            onPressed: () => context.go('/settings'),
            icon: const Icon(Icons.settings_outlined),
          ),
        ],
      ),
      body: const Column(
        children: [
          LinearProgressIndicator(minHeight: 3),
          Expanded(
            child: Center(
              child: Padding(
                padding: EdgeInsets.all(24),
                child: Text('Loading your 40-day path…'),
              ),
            ),
          ),
        ],
      ),
    );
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
                value: total == 0 ? 0 : loaded / total,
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
  const _InfoBanner();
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
              'Foundations, not fluency: recognize 1,000 Quranic lemmas, read with harakat, write core words, and speak guided ethical phrases. All 40 days are open. Complete lesson, review, writing, and speaking to mark a day done.',
              style: TextStyle(color: Colors.teal.shade900, height: 1.35),
            ),
          ),
        ],
      ),
    );
  }
}

class _TodayCard extends StatelessWidget {
  final int day;
  final String theme;
  final DayProgress progress;
  final VoidCallback onStart;
  const _TodayCard({
    required this.day,
    required this.theme,
    required this.progress,
    required this.onStart,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      color: const Color(0xFF0F766E),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              progress.complete ? 'Track complete' : 'Today • Day $day',
              style: const TextStyle(
                color: Colors.white70,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              theme,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 20,
                fontWeight: FontWeight.w800,
              ),
            ),
            const SizedBox(height: 10),
            LinearProgressIndicator(
              value: progress.stepsDone / 4,
              minHeight: 8,
              backgroundColor: Colors.white24,
              valueColor: const AlwaysStoppedAnimation(Color(0xFFA7F3D0)),
            ),
            const SizedBox(height: 12),
            FilledButton(
              style: FilledButton.styleFrom(
                backgroundColor: Colors.white,
                foregroundColor: const Color(0xFF0F766E),
              ),
              onPressed: onStart,
              child: Text(progress.complete ? 'Review Day $day' : 'Start Day $day'),
            ),
          ],
        ),
      ),
    );
  }
}

class _HowToLearn extends StatelessWidget {
  const _HowToLearn();

  @override
  Widget build(BuildContext context) {
    const steps = [
      ('1', 'Listen', 'Play the ayah with a Qari, then read it word by word.'),
      ('2', 'Review', 'Flip 25 cards. Rate Again / Hard / Good / Easy.'),
      ('3', 'Write', 'Copy 5 core words and write one short sentence.'),
      ('4', 'Speak', 'Hear 3 phrases, repeat aloud, then mark the day complete.'),
    ];
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'How to learn each day',
              style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
            ),
            const SizedBox(height: 10),
            ...steps.map(
              (s) => Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    CircleAvatar(
                      radius: 12,
                      backgroundColor: const Color(0xFFCCFBF1),
                      child: Text(
                        s.$1,
                        style: const TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.w800,
                          color: Color(0xFF0F766E),
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text.rich(
                        TextSpan(
                          children: [
                            TextSpan(
                              text: '${s.$2}: ',
                              style: const TextStyle(fontWeight: FontWeight.w700),
                            ),
                            TextSpan(text: s.$3),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DayCard extends StatelessWidget {
  final int day;
  final String theme;
  final String subtitle;
  final bool unlocked;
  final bool complete;
  final VoidCallback? onTap;
  const _DayCard({
    required this.day,
    required this.theme,
    required this.subtitle,
    required this.unlocked,
    required this.complete,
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
                    child: complete
                        ? Icon(Icons.check_rounded, color: color)
                        : unlocked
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
