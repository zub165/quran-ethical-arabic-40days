import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../home/home_screen.dart';

class WritingScreen extends ConsumerStatefulWidget {
  final int day;
  const WritingScreen({super.key, required this.day});

  @override
  ConsumerState<WritingScreen> createState() => _WritingScreenState();
}

class _WritingScreenState extends ConsumerState<WritingScreen> {
  final _sentenceController = TextEditingController();
  bool _showModel = false;

  @override
  void dispose() {
    _sentenceController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final async = ref.watch(writingDataProvider(widget.day));
    return Scaffold(
      appBar: AppBar(title: Text('Write • Day ${widget.day}')),
      body: async.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) =>
            Center(child: Text('Could not load writing drill: $e')),
        data: (data) {
          final (lesson, traceWords) = data;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                'Trace & copy',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              const Text(
                'Copy these words on paper or type them. Web/mobile handwriting recognition is added in Phase 3.',
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 12,
                runSpacing: 12,
                children: traceWords
                    .map(
                      (w) => Card(
                        child: Padding(
                          padding: const EdgeInsets.all(12),
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Directionality(
                                textDirection: TextDirection.rtl,
                                child: Text(
                                  w.lemma,
                                  style: AppTheme.arabicDisplay(size: 36),
                                ),
                              ),
                              const SizedBox(height: 4),
                              Text(
                                w.gloss,
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                              Text(
                                w.root,
                                style: Theme.of(context).textTheme.bodySmall,
                              ),
                            ],
                          ),
                        ),
                      ),
                    )
                    .toList(),
              ),
              const SizedBox(height: 24),
              Text(
                'Write a sentence',
                style: Theme.of(context).textTheme.titleLarge,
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
                  Text(
                    '${_sentenceController.text.trim().split(RegExp(r"\s+")).where((s) => s.isNotEmpty).length} words',
                  ),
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
              const SizedBox(height: 24),
              const Card(
                child: Padding(
                  padding: EdgeInsets.all(16),
                  child: Text(
                    'MVP note: this is self-checked writing. Production adds stroke tracing, '
                    'ML Kit digital ink recognition on Android/iOS, and a canvas stroke matcher on web.',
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

final writingDataProvider = FutureProvider.family((ref, int day) async {
  final svc = ref.watch(contentServiceProvider);
  final lesson = await svc.loadLesson(day);
  await svc.loadPackWords('day1-speech-truth-v1');
  final traceWords = lesson.traceWordIds
      .map((id) => svc.wordById(id))
      .whereType<dynamic>()
      .toList();
  // cast back safely
  return (lesson, traceWords.cast());
});
