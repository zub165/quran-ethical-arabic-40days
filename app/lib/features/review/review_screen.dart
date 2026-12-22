import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../core/theme/app_theme.dart';
import '../../shared/models/word_entry.dart';
import '../../shared/providers.dart';

/// MVP review: local in-memory queue with self-rating.
/// Production: persist FSRS Card state in Drift and schedule by due date.
class ReviewScreen extends ConsumerStatefulWidget {
  final int day;
  const ReviewScreen({super.key, required this.day});

  @override
  ConsumerState<ReviewScreen> createState() => _ReviewScreenState();
}

class _ReviewScreenState extends ConsumerState<ReviewScreen> {
  int _index = 0;
  bool _revealed = false;
  final Map<String, int> _ratings = {}; // wordId -> 1..4

  @override
  Widget build(BuildContext context) {
    final wordsAsync = ref.watch(_reviewWordsProvider(widget.day));
    return Scaffold(
      appBar: AppBar(title: Text('Review • Day ${widget.day}')),
      body: wordsAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Could not load review: $e')),
        data: (words) {
          if (words.isEmpty) {
            return const Center(child: Text('No words to review.'));
          }
          if (_index >= words.length) {
            return _DoneView(ratings: _ratings, total: words.length);
          }
          final word = words[_index];
          return Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  'Card ${_index + 1} of ${words.length}',
                  style: Theme.of(context).textTheme.labelLarge,
                ),
                const SizedBox(height: 8),
                LinearProgressIndicator(value: _index / words.length),
                const Spacer(),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      children: [
                        const Text('What does this word mean?'),
                        const SizedBox(height: 16),
                        Directionality(
                          textDirection: TextDirection.rtl,
                          child: Text(
                            word.lemma,
                            style: AppTheme.arabicDisplay(size: 48),
                            textAlign: TextAlign.center,
                          ),
                        ),
                        const SizedBox(height: 12),
                        Text(
                          word.root,
                          style: Theme.of(context).textTheme.bodyLarge,
                        ),
                        const SizedBox(height: 16),
                        if (_revealed) ...[
                          const Divider(),
                          const SizedBox(height: 8),
                          Text(
                            word.gloss,
                            style: Theme.of(context).textTheme.headlineSmall,
                          ),
                          const SizedBox(height: 4),
                          Text(word.simpleMeaning),
                          if (word.note != null) ...[
                            const SizedBox(height: 8),
                            Text(word.note!, textAlign: TextAlign.center),
                          ],
                        ] else
                          FilledButton.tonal(
                            onPressed: () => setState(() => _revealed = true),
                            child: const Text('Show answer'),
                          ),
                      ],
                    ),
                  ),
                ),
                const Spacer(),
                if (_revealed) ...[
                  const Text(
                    'How well did you know it?',
                    textAlign: TextAlign.center,
                  ),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      Expanded(
                        child: _RateButton(
                          label: 'Again',
                          color: Colors.red.shade300,
                          onTap: () => _rate(word, 1),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: _RateButton(
                          label: 'Hard',
                          color: Colors.orange.shade300,
                          onTap: () => _rate(word, 2),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: _RateButton(
                          label: 'Good',
                          color: Colors.green.shade300,
                          onTap: () => _rate(word, 3),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: _RateButton(
                          label: 'Easy',
                          color: Colors.teal.shade300,
                          onTap: () => _rate(word, 4),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  const Text(
                    'MVP: ratings stored in memory only. Next step: persist FSRS card state in Drift.',
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 12),
                  ),
                ],
              ],
            ),
          );
        },
      ),
    );
  }

  void _rate(WordEntry word, int rating) {
    setState(() {
      _ratings[word.id] = rating;
      _index++;
      _revealed = false;
    });
  }
}

final _reviewWordsProvider = FutureProvider.family<List<WordEntry>, int>((
  ref,
  int day,
) async {
  final data = await ref.watch(contentServiceProvider).loadDay(day);
  return data.words;
});

class _RateButton extends StatelessWidget {
  final String label;
  final Color color;
  final VoidCallback onTap;
  const _RateButton({
    required this.label,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return FilledButton(
      style: FilledButton.styleFrom(
        backgroundColor: color,
        foregroundColor: Colors.black87,
        padding: const EdgeInsets.symmetric(vertical: 14),
      ),
      onPressed: onTap,
      child: Text(label, style: const TextStyle(fontSize: 12)),
    );
  }
}

class _DoneView extends StatelessWidget {
  final Map<String, int> ratings;
  final int total;
  const _DoneView({required this.ratings, required this.total});

  @override
  Widget build(BuildContext context) {
    final good = ratings.values.where((v) => v >= 3).length;
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(
              Icons.check_circle_outline,
              size: 72,
              color: Colors.green,
            ),
            const SizedBox(height: 16),
            Text(
              'Review complete',
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 8),
            Text('$good / $total remembered well (Good/Easy).'),
            const SizedBox(height: 16),
            const Text(
              'In the full app, these ratings schedule the next review via FSRS.',
            ),
          ],
        ),
      ),
    );
  }
}
