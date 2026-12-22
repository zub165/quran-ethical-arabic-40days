import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../home/home_screen.dart';

class SpeakingScreen extends ConsumerWidget {
  final int day;
  const SpeakingScreen({super.key, required this.day});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final async = ref.watch(speakingDataProvider(day));
    return Scaffold(
      appBar: AppBar(title: Text('Speak • Day $day')),
      body: async.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) =>
            Center(child: Text('Could not load speaking drill: $e')),
        data: (lesson) {
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Text(
                'Shadow & speak',
                style: Theme.of(context).textTheme.titleLarge,
              ),
              const SizedBox(height: 8),
              const Text(
                'Listen to the model phrase, then say it aloud. MVP uses self-assessment; '
                'production adds Arabic ASR (speech_to_text) and pronunciation scoring.',
              ),
              const SizedBox(height: 12),
              ...lesson.speakingPhrases.map(
                (p) => Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: Align(
                            alignment: Alignment.centerRight,
                            child: Text(
                              p.arabic,
                              style: AppTheme.arabicDisplay(size: 30),
                            ),
                          ),
                        ),
                        const SizedBox(height: 8),
                        if (p.transliteration != null)
                          Text(
                            p.transliteration!,
                            style: const TextStyle(fontStyle: FontStyle.italic),
                          ),
                        Text(p.translation),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 8,
                          children: [
                            OutlinedButton.icon(
                              onPressed: () {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text(
                                      'Model audio playback will use just_audio/TTS in the full build.',
                                    ),
                                  ),
                                );
                              },
                              icon: const Icon(Icons.play_arrow),
                              label: const Text('Play model'),
                            ),
                            OutlinedButton.icon(
                              onPressed: () {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text(
                                      'Recording will use speech_to_text / microphone in the full build.',
                                    ),
                                  ),
                                );
                              },
                              icon: const Icon(Icons.mic),
                              label: const Text('Record'),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Card(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Self-check',
                        style: Theme.of(context).textTheme.titleMedium,
                      ),
                      const SizedBox(height: 8),
                      const Text(
                        'After recording, rate yourself honestly. ASR is a feedback aid, not a gate.',
                      ),
                      const SizedBox(height: 8),
                      Wrap(
                        spacing: 8,
                        children: [
                          ActionChip(
                            label: const Text('I struggled'),
                            onPressed: () {},
                          ),
                          ActionChip(
                            label: const Text('Mostly right'),
                            onPressed: () {},
                          ),
                          ActionChip(
                            label: const Text('Clear & confident'),
                            onPressed: () {},
                          ),
                        ],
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

final speakingDataProvider = FutureProvider.family((ref, int day) async {
  final svc = ref.watch(contentServiceProvider);
  await svc.loadPackWords('day1-speech-truth-v1');
  return svc.loadLesson(day);
});
