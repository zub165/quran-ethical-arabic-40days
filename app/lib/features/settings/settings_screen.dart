import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../config/legal_urls.dart';
import '../../core/theme/app_theme.dart';
import '../../l10n/app_localizations.dart';
import '../../shared/providers.dart';
import '../../shared/services/quran_audio_service.dart';

class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  Future<void> _open(String url) async {
    final uri = Uri.parse(url);
    await launchUrl(uri, mode: LaunchMode.externalApplication);
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final l10n = AppLocalizations.of(context);
    final settings = ref.watch(appSettingsProvider);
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
        title: Text(l10n.settings),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded),
          onPressed: () => context.go('/'),
        ),
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Text(
              l10n.appearance,
              style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
            ),
            const SizedBox(height: 8),
            Text(
              l10n.selectTheme,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 8),
            GridView.count(
              crossAxisCount: 4,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: 8,
              crossAxisSpacing: 8,
              childAspectRatio: 0.86,
              children: [
                for (final palette in AppTheme.palettes)
                  _ThemeSwatch(
                    palette: palette,
                    selected: settings.themeId == palette.id,
                    onTap: () =>
                        ref.read(appSettingsProvider).setThemeId(palette.id),
                  ),
              ],
            ),
            const SizedBox(height: 16),
            Text(
              l10n.selectLanguage,
              style: const TextStyle(fontWeight: FontWeight.w600),
            ),
            const SizedBox(height: 8),
            Card(
              child: Column(
                children: [
                  for (final locale in AppLocalizations.supportedLocales)
                    ListTile(
                      title: Text(
                        AppLocalizations.languageLabels[locale.languageCode] ??
                            locale.languageCode,
                      ),
                      trailing: settings.languageCode == locale.languageCode
                          ? Icon(
                              Icons.check_circle,
                              color: Theme.of(context).colorScheme.primary,
                            )
                          : null,
                      onTap: () => ref
                          .read(appSettingsProvider)
                          .setLanguageCode(locale.languageCode),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 16),
            Text(
              l10n.qari,
              style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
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
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.onSurfaceVariant,
                        height: 1.35,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              l10n.progress,
              style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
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
            const SizedBox(height: 16),
            Text(
              l10n.legal,
              style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
            ),
            const SizedBox(height: 8),
            Card(
              child: Column(
                children: [
                  ListTile(
                    leading: const Icon(Icons.privacy_tip_outlined),
                    title: Text(l10n.privacy),
                    onTap: () => _open(LegalUrls.privacy),
                  ),
                  ListTile(
                    leading: const Icon(Icons.support_agent_outlined),
                    title: Text(l10n.support),
                    onTap: () => _open(LegalUrls.support),
                  ),
                  ListTile(
                    leading: const Icon(Icons.delete_outline),
                    title: const Text('Delete account & data'),
                    subtitle: Text(l10n.deleteData),
                    onTap: () => _open(LegalUrls.deleteAccount),
                  ),
                  if (kIsWeb)
                    ListTile(
                      leading: const Icon(Icons.public_outlined),
                      title: const Text('Website'),
                      onTap: () => _open(LegalUrls.pay),
                    ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            FilledButton.tonal(
              onPressed: () async {
                final ok = await showDialog<bool>(
                  context: context,
                  builder: (context) => AlertDialog(
                    title: const Text('Delete local data?'),
                    content: const Text(
                      'This clears completed days, ratings, streak, Qari, theme, and language on this device.',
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
                  await ref.read(appSettingsProvider).reset();
                }
              },
              child: Text(l10n.deleteData),
            ),
          ],
        ),
      ),
    );
  }
}

class _ThemeSwatch extends StatelessWidget {
  final AppPalette palette;
  final bool selected;
  final VoidCallback onTap;

  const _ThemeSwatch({
    required this.palette,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(14),
      child: Column(
        children: [
          Expanded(
            child: DecoratedBox(
              decoration: BoxDecoration(
                color: palette.swatch,
                borderRadius: BorderRadius.circular(14),
                border: Border.all(
                  color: selected
                      ? Theme.of(context).colorScheme.primary
                      : Colors.black12,
                  width: selected ? 3 : 1,
                ),
              ),
              child: selected
                  ? const Center(
                      child: Icon(Icons.check, color: Colors.white),
                    )
                  : const SizedBox.expand(),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            palette.label,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }
}
