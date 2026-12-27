import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:go_router/go_router.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/models/lesson.dart';
import '../../shared/providers.dart';
import '../../shared/services/quran_audio_service.dart';
import '../../shared/widgets/audio_play_button.dart';

class SpeakingScreen extends ConsumerStatefulWidget {
  final int day;
  const SpeakingScreen({super.key, required this.day});

  @override
  ConsumerState<SpeakingScreen> createState() => _SpeakingScreenState();
}

class _SpeakingScreenState extends ConsumerState<SpeakingScreen> {
  final FlutterTts _tts = FlutterTts();
  final Set<int> _practiced = {};

  @override
  void initState() {
    super.initState();
    _tts.setLanguage('ar');
    _tts.setSpeechRate(0.4);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      ref.read(progressServiceProvider).markStep(widget.day, lesson: true);
    });
  }

  @override
  void dispose() {
    _tts.stop();
    super.dispose();
  }

  Future<void> _speak(String text) async {
    await _tts.stop();
    await _tts.speak(text);
  }

  @override
  Widget build(BuildContext context) {
    final async = ref.watch(speakingDataProvider(widget.day));
    final recitersAsync = ref.watch(recitersProvider);
    final selectedReciterId = ref.watch(selectedReciterIdProvider);

    return Scaffold(
      appBar: AppBar(
        title: Text('Speak • Day ${widget.day}'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.go('/writing/${widget.day}'),
        ),
      ),
      body: async.when(
        loading: () => const Column(
          children: [
            LinearProgressIndicator(minHeight: 3),
            Expanded(child: Center(child: Text('Loading speaking drill…'))),
          ],
        ),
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
                      'Listen to the ayah, then repeat it slowly. Practice phrases use the device Arabic voice.',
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
                        label: 'Play ayah ${ayah.verseKey}',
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
              ...lesson.speakingPhrases.asMap().entries.map((entry) {
                final i = entry.key;
                final p = entry.value;
                final done = _practiced.contains(i);
                return Card(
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
                        if (p.transliteration != null &&
                            p.transliteration!.isNotEmpty)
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
                              label: const Text('Hear model'),
                              onPressed: () => _speak(p.arabic),
                            ),
                            ActionChip(
                              avatar: Icon(
                                done ? Icons.check : Icons.record_voice_over,
                                size: 18,
                              ),
                              label: Text(done ? 'Practiced' : 'I repeated it'),
                              onPressed: () =>
                                  setState(() => _practiced.add(i)),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                );
              }),
              const SizedBox(height: 12),
              FilledButton(
                onPressed: () async {
                  await ref
                      .read(progressServiceProvider)
                      .markStep(widget.day, speaking: true);
                  if (!context.mounted) return;
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text(
                        widget.day < 40
                            ? 'Day ${widget.day} speaking saved. Finish any remaining steps to mark the day complete.'
                            : 'You completed the 40-day track.',
                      ),
                    ),
                  );
                  context.go('/');
                },
                child: Text(
                  widget.day < 40
                      ? 'Finish Day ${widget.day}'
                      : 'Finish the 40-day track',
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

final speakingDataProvider = FutureProvider.family<DailyLesson, int>((
  ref,
  int day,
) async {
  final svc = ref.watch(contentServiceProvider);
  await svc.ensureAllWordsLoaded();
  return svc.loadLesson(day);
});
