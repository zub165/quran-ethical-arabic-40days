import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../shared/providers.dart';
import '../../shared/services/quran_audio_service.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final progress = ref.watch(progressProvider);
    final recitersAsync = ref.watch(recitersProvider);
    final selectedId = ref.watch(selectedReciterIdProvider);
    final reciters =
        recitersAsync.valueOrNull ?? QuranAudioService.curatedReciters;
    final selected = reciters.firstWhere(
      (r) => r.id == selectedId,
      orElse: () => QuranAudioService.reciterById(selectedId),
    );

    return Scaffold(
      appBar: AppBar(
        title: const Text('Settings'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.go('/'),
        ),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Qari',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
          ),
          const SizedBox(height: 8),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  DropdownButtonFormField<int>(
                    key: ValueKey(selected.id),
                    // ignore: deprecated_member_use
                    value: selected.id,
                    isExpanded: true,
                    decoration: const InputDecoration(
                      labelText: 'Qari (reciter)',
                      border: OutlineInputBorder(),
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
                        ref.read(appSettingsProvider).setReciterId(v);
                      }
                    },
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Lesson and speaking audio use this Qari. Current: ${selected.label}.',
                    style: TextStyle(color: Colors.grey.shade700, height: 1.35),
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'Progress',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
          ),
          const SizedBox(height: 8),
          Card(
            child: ListTile(
              title: const Text('Days completed'),
              subtitle: Text('${progress.completedDays} of 40'),
            ),
          ),
          Card(
            child: ListTile(
              title: const Text('Study streak'),
              subtitle: Text('${progress.streak} day(s)'),
            ),
          ),
          Card(
            child: ListTile(
              title: const Text('Words remembered well'),
              subtitle: Text(
                '${progress.wordsStrong} of ${progress.wordsRated} reviewed',
              ),
            ),
          ),
          const SizedBox(height: 16),
          const Text(
            'How this course works',
            style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
          ),
          const SizedBox(height: 8),
          const Text(
            'Each day has one ayah, 25 lemmas, a review, a writing drill, and three speaking phrases. All 40 days are open. Finish the four steps to mark a day complete. Content is marked unreviewed until a scholar signs off.',
          ),
          const SizedBox(height: 20),
          FilledButton.tonal(
            onPressed: () async {
              final ok = await showDialog<bool>(
                context: context,
                builder: (context) => AlertDialog(
                  title: const Text('Delete local data?'),
                  content: const Text(
                    'This clears completed days, ratings, streak, and the saved Qari on this device.',
                  ),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context, false),
                      child: const Text('Cancel'),
                    ),
                    FilledButton(
                      onPressed: () => Navigator.pop(context, true),
                      child: const Text('Delete'),
                    ),
                  ],
                ),
              );
              if (ok == true) {
                await ref.read(progressServiceProvider).reset();
                await ref.read(appSettingsProvider).setReciterId(7);
              }
            },
            child: const Text('Delete local data'),
          ),
        ],
      ),
    );
  }
}
