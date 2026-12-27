import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/models/lesson.dart';
import '../../shared/models/word_entry.dart';
import '../../shared/providers.dart';

class WritingScreen extends ConsumerStatefulWidget {
  final int day;
  const WritingScreen({super.key, required this.day});

  @override
  ConsumerState<WritingScreen> createState() => _WritingScreenState();
}

class _WritingScreenState extends ConsumerState<WritingScreen> {
  final _sentenceController = TextEditingController();
  final Map<String, TextEditingController> _copies = {};
  bool _showModel = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref.read(progressServiceProvider).markStep(widget.day, lesson: true);
    });
  }

  @override
  void dispose() {
    _sentenceController.dispose();
    for (final c in _copies.values) {
      c.dispose();
    }
    super.dispose();
  }

  TextEditingController _copyFor(String id) {
    return _copies.putIfAbsent(id, TextEditingController.new);
  }

  @override
  Widget build(BuildContext context) {
    final async = ref.watch(writingDataProvider(widget.day));
    return Scaffold(
      appBar: AppBar(
        title: Text('Write • Day ${widget.day}'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.go('/review/${widget.day}'),
        ),
      ),
      body: async.when(
        loading: () => const Column(
          children: [
            LinearProgressIndicator(minHeight: 3),
            Expanded(child: Center(child: Text('Loading writing drill…'))),
          ],
        ),
        error: (e, _) =>
            Center(child: Text('Could not load writing drill: $e')),
        data: (data) {
          final lesson = data.lesson;
          final traceWords = data.traceWords;
          final wordCount = _sentenceController.text
              .trim()
              .split(RegExp(r'\s+'))
              .where((s) => s.isNotEmpty)
              .length;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                'Trace & copy',
                style: Theme.of(context).textTheme.titleLarge
                    ?.copyWith(fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 8),
              const Text(
                'Look at each model word, then type it in Arabic. On paper, copy the same letters and harakat.',
              ),
              const SizedBox(height: 12),
              ...traceWords.map((w) {
                final controller = _copyFor(w.id);
                return Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      children: [
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: Text(
                            w.lemma,
                            style: AppTheme.arabicDisplay(size: 36),
                          ),
                        ),
                        Text(w.gloss),
                        const SizedBox(height: 8),
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: TextField(
                            controller: controller,
                            textAlign: TextAlign.right,
                            style: AppTheme.arabicDisplay(size: 24),
                            decoration: const InputDecoration(
                              border: OutlineInputBorder(),
                              hintText: 'انسخ الكلمة هنا',
                            ),
                            onChanged: (_) => setState(() {}),
                          ),
                        ),
                      ],
                    ),
                  ),
                );
              }),
              const SizedBox(height: 24),
              Text(
                'Write a sentence',
                style: Theme.of(context).textTheme.titleLarge
                    ?.copyWith(fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 8),
              Text(lesson.sentencePrompt),
              const SizedBox(height: 12),
              Directionality(
                textDirection: TextDirection.rtl,
                child: TextField(
                  controller: _sentenceController,
                  maxLines: 2,
                  style: AppTheme.arabicDisplay(size: 24),
                  decoration: const InputDecoration(
                    border: OutlineInputBorder(),
                    hintText: 'اكتب هنا...',
                  ),
                  onChanged: (_) => setState(() {}),
                ),
              ),
              const SizedBox(height: 12),
              Row(
                children: [
                  FilledButton.tonal(
                    onPressed: () => setState(() => _showModel = !_showModel),
                    child: Text(
                      _showModel ? 'Hide model' : 'Show model answer',
                    ),
                  ),
                  const SizedBox(width: 12),
                  Text('$wordCount words'),
                ],
              ),
              if (_showModel) ...[
                const SizedBox(height: 12),
                Card(
                  color: Theme.of(context).colorScheme.secondaryContainer,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text('Model answer'),
                        const SizedBox(height: 8),
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: Align(
                            alignment: Alignment.centerRight,
                            child: Text(
                              lesson.modelSentence,
                              style: AppTheme.arabicDisplay(size: 30),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ],
              const SizedBox(height: 20),
              FilledButton(
                onPressed: () async {
                  await ref
                      .read(progressServiceProvider)
                      .markStep(widget.day, writing: true);
                  if (context.mounted) context.go('/speaking/${widget.day}');
                },
                child: const Text('Writing done — continue to speaking'),
              ),
            ],
          );
        },
      ),
    );
  }
}

final writingDataProvider =
    FutureProvider.family<({DailyLesson lesson, List<WordEntry> traceWords}), int>((
      ref,
      int day,
    ) async {
      final svc = ref.watch(contentServiceProvider);
      await svc.ensureAllWordsLoaded();
      final lesson = await svc.loadLesson(day);
      final traceWords = lesson.traceWordIds
          .map((id) => svc.wordById(id))
          .whereType<WordEntry>()
          .toList();
      return (lesson: lesson, traceWords: traceWords);
    });
