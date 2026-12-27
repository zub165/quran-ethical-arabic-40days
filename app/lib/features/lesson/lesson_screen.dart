import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/models/lesson.dart';
import '../../shared/models/word_entry.dart';
import '../../shared/providers.dart';
import '../../shared/services/quran_audio_service.dart';
import '../../shared/widgets/audio_play_button.dart';

final dayContentProvider = FutureProvider.family((ref, int day) {
  return ref.watch(contentServiceProvider).loadDay(day);
});

class LessonScreen extends ConsumerWidget {
  final int day;
  const LessonScreen({super.key, required this.day});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final async = ref.watch(dayContentProvider(day));

    return Scaffold(
      body: async.when(
        loading: () => const Column(
          children: [
            LinearProgressIndicator(minHeight: 3),
            Expanded(child: Center(child: Text('Loading today’s lesson…'))),
          ],
        ),
        error: (e, _) => Center(child: Text('Could not load lesson: $e')),
        data: (data) {
          final lesson = data.lesson;
          final words = data.words;
          if (day < 1 || day > 40) {
            return Center(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text('Day $day is not part of this 40-day course.'),
                    const SizedBox(height: 12),
                    FilledButton(
                      onPressed: () => context.go('/'),
                      child: const Text('Back to path'),
                    ),
                  ],
                ),
              ),
            );
          }

          return CustomScrollView(
            slivers: [
              SliverAppBar(
                pinned: true,
                expandedHeight: 180,
                leading: IconButton(
                  icon: const Icon(Icons.arrow_back_rounded),
                  onPressed: () => context.go('/'),
                ),
                flexibleSpace: FlexibleSpaceBar(
                  background: Container(
                    decoration: const BoxDecoration(
                      gradient: LinearGradient(
                        colors: [Color(0xFF0F766E), Color(0xFF115E59)],
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                      ),
                    ),
                    child: SafeArea(
                      bottom: false,
                      child: Padding(
                        padding: const EdgeInsets.fromLTRB(56, 56, 20, 16),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'DAY $day · ${lesson.theme.toUpperCase()}',
                              style: const TextStyle(
                                color: Colors.white70,
                                fontSize: 11,
                                fontWeight: FontWeight.w700,
                                letterSpacing: 0.8,
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              lesson.title,
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 28,
                                fontWeight: FontWeight.w800,
                              ),
                            ),
                            const SizedBox(height: 6),
                            Text(
                              '${words.length} words • ${lesson.ayahs.length} ayah • read, write, speak',
                              style: const TextStyle(color: Colors.white70),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
                title: Text('Day $day'),
              ),
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(16, 16, 16, 28),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _SectionHeader(
                        icon: Icons.headphones_rounded,
                        title: 'Listen to Qari',
                        subtitle:
                            'Online recitation (Quran.com audio metadata)',
                      ),
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Consumer(
                                builder: (context, ref, _) {
                                  final reciterId = ref.watch(
                                    selectedReciterIdProvider,
                                  );
                                  final reciter = QuranAudioService.reciterById(
                                    reciterId,
                                  );
                                  return ListTile(
                                    contentPadding: EdgeInsets.zero,
                                    leading: const Icon(Icons.record_voice_over),
                                    title: Text(reciter.label),
                                    subtitle: const Text(
                                      'Change the Qari in Settings',
                                    ),
                                    trailing: const Icon(
                                      Icons.chevron_right_rounded,
                                    ),
                                    onTap: () => context.go('/settings'),
                                  );
                                },
                              ),
                              if (lesson.ayahs.isNotEmpty)
                                Consumer(
                                  builder: (context, ref, _) {
                                    final reciterId = ref.watch(
                                      selectedReciterIdProvider,
                                    );
                                    return AudioPlayButton(
                                      key: ValueKey(
                                        'lesson-${lesson.ayahs.first.verseKey}-$reciterId',
                                      ),
                                      label:
                                          'Play ayah ${lesson.ayahs.first.verseKey}',
                                      urlBuilder: () => ref
                                          .read(quranAudioServiceProvider)
                                          .fetchVerseAudioUrl(
                                            reciterId: reciterId,
                                            surah: lesson.ayahs.first.surah,
                                            ayah: lesson.ayahs.first.ayah,
                                          ),
                                    );
                                  },
                                ),
                              const SizedBox(height: 6),
                              Text(
                                'Voice comes from online Qari audio (Quran.com/EveryAyah).',
                                style: TextStyle(
                                  fontSize: 12,
                                  color: Colors.grey.shade700,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 18),
                      _SectionHeader(
                        icon: Icons.menu_book_rounded,
                        title: 'Read the ayah',
                        subtitle:
                            'Tap a highlighted word for root, meaning & ethics',
                      ),
                      for (final ayah in lesson.ayahs)
                        _AyahCard(
                          ayah: ayah,
                          wordLookup: {for (final w in words) w.id: w},
                        ),
                      const SizedBox(height: 18),
                      _SectionHeader(
                        icon: Icons.translate_rounded,
                        title: "Today's words",
                        subtitle: '${words.length} lemmas for recognition',
                      ),
                      ...words.map((w) => _WordTile(word: w)),
                      const SizedBox(height: 18),
                      _SectionHeader(
                        icon: Icons.fitness_center_rounded,
                        title: 'Practice',
                        subtitle: 'Complete the loop',
                      ),
                      _PracticeGrid(day: day),
                      const SizedBox(height: 16),
                      FilledButton.icon(
                        onPressed: () async {
                          await ref
                              .read(progressServiceProvider)
                              .markStep(day, lesson: true);
                          if (context.mounted) context.go('/review/$day');
                        },
                        icon: const Icon(Icons.style_rounded),
                        label: const Text('I read today’s words — start review'),
                      ),
                      const SizedBox(height: 16),
                      Container(
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: const Color(0xFFFFFBEB),
                          borderRadius: BorderRadius.circular(14),
                          border: Border.all(color: const Color(0xFFFDE68A)),
                        ),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            const Icon(
                              Icons.verified_outlined,
                              color: Color(0xFFB45309),
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: Text(
                                'Sample content is unreviewed (reviewed: false). A qualified Arabic teacher and Quran reviewer must sign off before publishing.',
                                style: TextStyle(
                                  color: Colors.amber.shade900,
                                  height: 1.35,
                                ),
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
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

class _SectionHeader extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  const _SectionHeader({
    required this.icon,
    required this.title,
    required this.subtitle,
  });
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.primaryContainer,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(
              icon,
              size: 18,
              color: Theme.of(context).colorScheme.primary,
            ),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                Text(
                  subtitle,
                  style: TextStyle(fontSize: 12, color: Colors.grey.shade700),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _AyahCard extends StatelessWidget {
  final LessonAyah ayah;
  final Map<String, WordEntry> wordLookup;
  const _AyahCard({required this.ayah, required this.wordLookup});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 6,
                  ),
                  decoration: BoxDecoration(
                    color: const Color(0xFFECFDF5),
                    borderRadius: BorderRadius.circular(999),
                  ),
                  child: Text(
                    'Surah ${ayah.surah} • Ayah ${ayah.ayah}',
                    style: const TextStyle(
                      color: Color(0xFF0F766E),
                      fontWeight: FontWeight.w700,
                      fontSize: 12,
                    ),
                  ),
                ),
                const Spacer(),
                _AyahPlayButton(surah: ayah.surah, ayah: ayah.ayah),
              ],
            ),
            const SizedBox(height: 16),
            Directionality(
              textDirection: TextDirection.rtl,
              child: Wrap(
                alignment: WrapAlignment.start,
                spacing: 8,
                runSpacing: 14,
                children: ayah.words.map((w) {
                  final entry = w.wordId == null ? null : wordLookup[w.wordId];
                  final isTarget = entry != null;
                  return InkWell(
                    borderRadius: BorderRadius.circular(12),
                    onTap: () => _showWordSheet(context, w, entry),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 10,
                        vertical: 8,
                      ),
                      decoration: BoxDecoration(
                        color: isTarget
                            ? const Color(0xFFF0FDFA)
                            : const Color(0xFFFAFAFA),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                          color: isTarget
                              ? const Color(0xFF99F6E4)
                              : Colors.grey.shade200,
                        ),
                      ),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            w.textUthmani,
                            style: AppTheme.arabicDisplay(size: 28),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            w.gloss,
                            style: TextStyle(
                              fontSize: 11,
                              color: Colors.grey.shade700,
                            ),
                          ),
                        ],
                      ),
                    ),
                  );
                }).toList(),
              ),
            ),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: const Color(0xFFF8FAFC),
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                ayah.translation,
                style: const TextStyle(height: 1.5, fontSize: 14),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showWordSheet(BuildContext context, LessonWord w, WordEntry? entry) {
    showModalBottomSheet(
      context: context,
      showDragHandle: true,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 28),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Center(
                child: Directionality(
                  textDirection: TextDirection.rtl,
                  child: Text(
                    w.textUthmani,
                    style: AppTheme.arabicDisplay(size: 44),
                  ),
                ),
              ),
              const SizedBox(height: 6),
              Center(
                child: Text(
                  entry?.gloss ?? w.gloss,
                  style: Theme.of(context).textTheme.titleLarge
                      ?.copyWith(fontWeight: FontWeight.w700),
                ),
              ),
              if (w.transliteration != null)
                Center(
                  child: Text(
                    w.transliteration!,
                    style: TextStyle(color: Colors.grey.shade600),
                  ),
                ),
              const SizedBox(height: 16),
              if (entry != null) ...[
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    _chip(context, 'Root', entry.root),
                    _chip(context, 'Pattern', entry.pattern),
                    _chip(context, 'POS', entry.pos),
                  ],
                ),
                const SizedBox(height: 14),
                _InfoRow('Simple meaning', entry.simpleMeaning),
                if (entry.note != null) _InfoRow('Ethics note', entry.note!),
                if (entry.exampleSentence != null) ...[
                  const SizedBox(height: 12),
                  const Text(
                    'Example',
                    style: TextStyle(fontWeight: FontWeight.w700),
                  ),
                  const SizedBox(height: 6),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: const Color(0xFFF0FDFA),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: Align(
                            alignment: Alignment.centerRight,
                            child: Text(
                              entry.exampleSentence!,
                              style: AppTheme.arabicDisplay(size: 24),
                            ),
                          ),
                        ),
                        if (entry.exampleSentenceGloss != null)
                          Padding(
                            padding: const EdgeInsets.only(top: 6),
                            child: Text(entry.exampleSentenceGloss!),
                          ),
                      ],
                    ),
                  ),
                ],
              ] else ...[
                _InfoRow('Root', w.root ?? '-'),
                _InfoRow('Lemma', w.lemma ?? '-'),
                const SizedBox(height: 8),
                Text(
                  'Context word (not a target vocabulary card for this day).',
                  style: TextStyle(color: Colors.grey.shade700),
                ),
              ],
            ],
          ),
        );
      },
    );
  }

  Widget _chip(BuildContext context, String label, String value) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 8),
      decoration: BoxDecoration(
        color: const Color(0xFFF8FAFC),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: Colors.grey.shade200),
      ),
      child: Text(
        '$label: $value',
        style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final String label;
  final String value;
  const _InfoRow(this.label, this.value);
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: RichText(
        text: TextSpan(
          style: Theme.of(context).textTheme.bodyMedium?.copyWith(height: 1.4),
          children: [
            TextSpan(
              text: '$label: ',
              style: const TextStyle(
                fontWeight: FontWeight.w700,
                color: Colors.black87,
              ),
            ),
            TextSpan(
              text: value,
              style: const TextStyle(color: Colors.black87),
            ),
          ],
        ),
      ),
    );
  }
}

class _WordTile extends StatelessWidget {
  final WordEntry word;
  const _WordTile({required this.word});

  @override
  Widget build(BuildContext context) {
    final isProduction = word.productionTier == 'production';
    return Card(
      child: ListTile(
        contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
        leading: Container(
          width: 58,
          height: 58,
          decoration: BoxDecoration(
            color: const Color(0xFFF0FDFA),
            borderRadius: BorderRadius.circular(14),
          ),
          child: Center(
            child: Directionality(
              textDirection: TextDirection.rtl,
              child: Text(
                word.lemma,
                style: AppTheme.arabicDisplay(size: 22),
                textAlign: TextAlign.center,
              ),
            ),
          ),
        ),
        title: Text(
          word.gloss,
          style: const TextStyle(fontWeight: FontWeight.w700),
        ),
        subtitle: Text(
          '${word.root}  •  ${word.pattern}  •  ${word.simpleMeaning}',
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
        ),
        trailing: Container(
          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 5),
          decoration: BoxDecoration(
            color: isProduction
                ? const Color(0xFFFEF3C7)
                : const Color(0xFFEFF6FF),
            borderRadius: BorderRadius.circular(999),
          ),
          child: Text(
            isProduction ? 'speak/write' : 'recognize',
            style: TextStyle(
              fontSize: 10,
              fontWeight: FontWeight.w700,
              color: isProduction
                  ? const Color(0xFFB45309)
                  : const Color(0xFF1D4ED8),
            ),
          ),
        ),
        onTap: () => _showWordSheet(context, word),
      ),
    );
  }

  void _showWordSheet(BuildContext context, WordEntry word) {
    showModalBottomSheet(
      context: context,
      showDragHandle: true,
      builder: (context) => Padding(
        padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Center(
              child: Directionality(
                textDirection: TextDirection.rtl,
                child: Text(
                  word.lemma,
                  style: AppTheme.arabicDisplay(size: 42),
                ),
              ),
            ),
            Center(
              child: Text(
                word.gloss,
                style: Theme.of(context).textTheme.titleLarge
                    ?.copyWith(fontWeight: FontWeight.w700),
              ),
            ),
            const SizedBox(height: 12),
            _InfoRow('Root', word.root),
            _InfoRow('Pattern', word.pattern),
            _InfoRow('Simple meaning', word.simpleMeaning),
            if (word.note != null) _InfoRow('Ethics note', word.note!),
          ],
        ),
      ),
    );
  }
}

class _PracticeGrid extends StatelessWidget {
  final int day;
  const _PracticeGrid({required this.day});

  @override
  Widget build(BuildContext context) {
    Widget card({
      required Color color,
      required IconData icon,
      required String title,
      required String sub,
      required String route,
    }) {
      return InkWell(
        onTap: () => context.go(route),
        borderRadius: BorderRadius.circular(18),
        child: Ink(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: color,
            borderRadius: BorderRadius.circular(18),
            border: Border.all(color: Colors.grey.shade200),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: const Color(0xFF0F766E)),
              const Spacer(),
              Text(
                title,
                style: const TextStyle(
                  fontWeight: FontWeight.w800,
                  fontSize: 16,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                sub,
                style: TextStyle(fontSize: 12, color: Colors.grey.shade700),
              ),
            ],
          ),
        ),
      );
    }

    return GridView.count(
      crossAxisCount: 3,
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      crossAxisSpacing: 10,
      mainAxisSpacing: 10,
      childAspectRatio: 0.95,
      children: [
        card(
          color: const Color(0xFFF0FDFA),
          icon: Icons.style_rounded,
          title: 'Review',
          sub: 'FSRS-style cards',
          route: '/review/$day',
        ),
        card(
          color: const Color(0xFFFFFBEB),
          icon: Icons.edit_rounded,
          title: 'Write',
          sub: 'Trace & compose',
          route: '/writing/$day',
        ),
        card(
          color: const Color(0xFFEFF6FF),
          icon: Icons.mic_rounded,
          title: 'Speak',
          sub: 'Shadow a Qari',
          route: '/speaking/$day',
        ),
      ],
    );
  }
}

class _AyahPlayButton extends ConsumerWidget {
  final int surah;
  final int ayah;
  const _AyahPlayButton({required this.surah, required this.ayah});
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final reciterId = ref.watch(selectedReciterIdProvider);
    return AudioPlayButton(
      key: ValueKey('ayah-$surah-$ayah-$reciterId'),
      compact: true,
      label: 'Play',
      urlBuilder: () => ref.read(quranAudioServiceProvider).fetchVerseAudioUrl(
        reciterId: reciterId,
        surah: surah,
        ayah: ayah,
      ),
    );
  }
}
