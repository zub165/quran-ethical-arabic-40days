import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/models/lesson.dart';
import '../../shared/models/word_entry.dart';
import '../home/home_screen.dart';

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
      appBar: AppBar(
        title: Text('Day $day'),
        actions: [
          IconButton(
            tooltip: 'Home',
            onPressed: () => context.go('/'),
            icon: const Icon(Icons.home_outlined),
          ),
        ],
      ),
      body: async.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Could not load lesson: $e')),
        data: (data) {
          final lesson = data.lesson;
          final words = data.words;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                lesson.title,
                style: Theme.of(context).textTheme.headlineSmall,
              ),
              const SizedBox(height: 4),
              Text(
                lesson.theme,
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const SizedBox(height: 12),
              _SectionLabel('Read the ayah'),
              for (final ayah in lesson.ayahs)
                _AyahCard(
                  ayah: ayah,
                  wordLookup: {for (final w in words) w.id: w},
                ),
              const SizedBox(height: 12),
              _SectionLabel('Today\'s words (${words.length})'),
              ...words.map((w) => _WordTile(word: w)),
              const SizedBox(height: 16),
              _SectionLabel('Practice'),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  FilledButton.icon(
                    onPressed: () => context.go('/review/$day'),
                    icon: const Icon(Icons.style),
                    label: const Text('Review cards'),
                  ),
                  OutlinedButton.icon(
                    onPressed: () => context.go('/writing/$day'),
                    icon: const Icon(Icons.edit),
                    label: const Text('Write'),
                  ),
                  OutlinedButton.icon(
                    onPressed: () => context.go('/speaking/$day'),
                    icon: const Icon(Icons.mic),
                    label: const Text('Speak'),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Text(
                    'Review note: this sample content is marked unreviewed (reviewed: false). '
                    'Do not publish to learners until an Arabic teacher and Quran reviewer sign off.',
                    style: TextStyle(
                      color: Theme.of(context).colorScheme.error,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 24),
            ],
          );
        },
      ),
    );
  }
}

class _SectionLabel extends StatelessWidget {
  final String text;
  const _SectionLabel(this.text);
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Text(
        text,
        style: Theme.of(context).textTheme.titleMedium
            ?.copyWith(fontWeight: FontWeight.bold),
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
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              'Surah ${ayah.surah}:${ayah.ayah}',
              style: Theme.of(context).textTheme.labelLarge,
            ),
            const SizedBox(height: 12),
            Directionality(
              textDirection: TextDirection.rtl,
              child: Wrap(
                alignment: WrapAlignment.start,
                spacing: 8,
                runSpacing: 12,
                children: ayah.words.map((w) {
                  final entry = w.wordId == null ? null : wordLookup[w.wordId];
                  final isTarget = entry != null;
                  return InkWell(
                    borderRadius: BorderRadius.circular(8),
                    onTap: () => _showWordSheet(context, w, entry),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 8,
                        vertical: 6,
                      ),
                      decoration: BoxDecoration(
                        color: isTarget
                            ? Theme.of(context).colorScheme.primaryContainer
                                  .withValues(alpha: 0.6)
                            : null,
                        borderRadius: BorderRadius.circular(8),
                        border: isTarget
                            ? Border.all(
                                color: Theme.of(context).colorScheme.primary
                                    .withValues(alpha: 0.3),
                              )
                            : null,
                      ),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text(
                            w.textUthmani,
                            style: AppTheme.arabicDisplay(size: 28),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            w.gloss,
                            style: Theme.of(context).textTheme.bodySmall,
                          ),
                        ],
                      ),
                    ),
                  );
                }).toList(),
              ),
            ),
            const SizedBox(height: 12),
            const Divider(),
            Text(
              ayah.translation,
              style: Theme.of(context).textTheme.bodyMedium,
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
      builder: (context) {
        return Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Directionality(
                textDirection: TextDirection.rtl,
                child: Align(
                  alignment: Alignment.centerRight,
                  child: Text(
                    w.textUthmani,
                    style: AppTheme.arabicDisplay(size: 40),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Text(
                entry?.gloss ?? w.gloss,
                style: Theme.of(context).textTheme.titleLarge,
              ),
              if (w.transliteration != null)
                Text(
                  w.transliteration!,
                  style: Theme.of(context).textTheme.bodyMedium,
                ),
              const SizedBox(height: 12),
              if (entry != null) ...[
                _InfoRow('Root', entry.root),
                _InfoRow('Pattern', entry.pattern),
                _InfoRow('Part of speech', entry.pos),
                _InfoRow('Simple meaning', entry.simpleMeaning),
                if (entry.note != null) _InfoRow('Ethics note', entry.note!),
                if (entry.exampleSentence != null) ...[
                  const SizedBox(height: 8),
                  const Text(
                    'Example',
                    style: TextStyle(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 4),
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
                    Text(entry.exampleSentenceGloss!),
                ],
              ] else ...[
                _InfoRow('Root', w.root ?? '-'),
                _InfoRow('Lemma', w.lemma ?? '-'),
                const SizedBox(height: 8),
                const Text(
                  'This token is shown for context. Target vocabulary is highlighted in the ayah.',
                ),
              ],
            ],
          ),
        );
      },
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
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: RichText(
        text: TextSpan(
          style: Theme.of(context).textTheme.bodyMedium,
          children: [
            TextSpan(
              text: '$label: ',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),
            TextSpan(text: value),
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
    return Card(
      child: ListTile(
        leading: SizedBox(
          width: 56,
          child: Directionality(
            textDirection: TextDirection.rtl,
            child: Text(
              word.lemma,
              style: AppTheme.arabicDisplay(size: 24),
              textAlign: TextAlign.center,
            ),
          ),
        ),
        title: Text(word.gloss),
        subtitle: Text('${word.root} • ${word.pattern} • ${word.pos}'),
        trailing: word.productionTier == 'production'
            ? const Chip(label: Text('write/speak'))
            : const Chip(label: Text('recognize')),
        onTap: () => showModalBottomSheet(
          context: context,
          showDragHandle: true,
          builder: (context) => Padding(
            padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Directionality(
                  textDirection: TextDirection.rtl,
                  child: Align(
                    alignment: Alignment.centerRight,
                    child: Text(
                      word.lemma,
                      style: AppTheme.arabicDisplay(size: 40),
                    ),
                  ),
                ),
                Text(word.gloss, style: Theme.of(context).textTheme.titleLarge),
                const SizedBox(height: 8),
                _InfoRow('Root', word.root),
                _InfoRow('Pattern', word.pattern),
                _InfoRow('Simple meaning', word.simpleMeaning),
                if (word.note != null) _InfoRow('Ethics note', word.note!),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
