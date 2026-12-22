import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/providers.dart';
import '../../shared/services/quran_audio_service.dart';
import '../../shared/widgets/audio_play_button.dart';

class SpeakingScreen extends ConsumerWidget {
  final int day;
  const SpeakingScreen({super.key, required this.day});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final async = ref.watch(speakingDataProvider(day));
    final recitersAsync = ref.watch(recitersProvider);
    final selectedReciterId = ref.watch(selectedReciterIdProvider);

    return Scaffold(
      appBar: AppBar(title: Text('Speak • Day $day')),
      body: async.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) =>
            Center(child: Text('Could not load speaking drill: $e')),
        data: (lesson) {
          final reciters =
              recitersAsync.valueOrNull ?? QuranAudioService.curatedReciters;
          final selected = reciters.firstWhere(
            (r) => r.id == selectedReciterId,
            orElse: () => reciters.first,
          );
          final ayah = lesson.ayahs.isNotEmpty ? lesson.ayahs.first : null;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0xFFEFF6FF), Color(0xFFF0FDFA)],
                  ),
                  borderRadius: BorderRadius.circular(20),
                  border: Border.all(color: const Color(0xFFBFDBFE)),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text(
                      'Shadow a Qari',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    const SizedBox(height: 6),
                    const Text(
                      'Listen to a real Qari recitation online, then repeat the phrase aloud. Use self-check honestly (ASR comes next).',
                    ),
                    const SizedBox(height: 12),
                    DropdownButtonFormField<int>(
                      key: ValueKey(selected.id),
                      // ignore: deprecated_member_use
                      value: selected.id,
                      isExpanded: true,
                      decoration: const InputDecoration(
                        labelText: 'Qari voice (online)',
                        border: OutlineInputBorder(),
                        filled: true,
                        fillColor: Colors.white,
                      ),
                      items: reciters
                          .map(
                            (r) => DropdownMenuItem<int>(
                              value: r.id,
                              child: Text(
                                r.label,
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          )
                          .toList(),
                      onChanged: (v) {
                        if (v != null) {
                          ref.read(selectedReciterIdProvider.notifier).state =
                              v;
                        }
                      },
                    ),
                    if (ayah != null) ...[
                      const SizedBox(height: 12),
                      AudioPlayButton(
                        label:
                            'Play ayah ${ayah.verseKey} by ${selected.name.split(' ').last}',
                        urlBuilder: () async => QuranAudioService.everyAyahUrl(
                          surah: ayah.surah,
                          ayah: ayah.ayah,
                          reciterId: selected.id,
                        ),
                      ),
                    ],
                  ],
                ),
              ),
              const SizedBox(height: 16),
              Text(
                'Practice phrases',
                style: Theme.of(context).textTheme.titleLarge
                    ?.copyWith(fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 8),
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
                            style: TextStyle(
                              fontStyle: FontStyle.italic,
                              color: Colors.grey.shade700,
                            ),
                          ),
                        const SizedBox(height: 2),
                        Text(p.translation),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 8,
                          runSpacing: 8,
                          children: [
                            ActionChip(
                              avatar: const Icon(Icons.volume_up, size: 18),
                              label: const Text('Hear model (TTS)'),
                              onPressed: () {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text(
                                      'Phrase TTS uses flutter_tts in full build. Ayah uses real Qari audio above.',
                                    ),
                                  ),
                                );
                              },
                            ),
                            ActionChip(
                              avatar: const Icon(Icons.mic, size: 18),
                              label: const Text('Record me'),
                              onPressed: () {
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(
                                    content: Text(
                                      'Recording/ASR uses speech_to_text in full build.',
                                    ),
                                  ),
                                );
                              },
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Text(
                'Voice source: ayah recitation is played from online Qari audio (Quran.com CDN metadata + everyayah.com per-ayah mp3), with selectable reciter. Phrase-level model voice will use device TTS or pre-generated audio in the content pack.',
                style: TextStyle(fontSize: 12, color: Colors.grey.shade700),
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
