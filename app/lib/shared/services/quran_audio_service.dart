import 'dart:convert';

import 'package:http/http.dart' as http;

/// Online Quran metadata/audio via Quran.com API (api.quran.com).
///
/// Used for Qari (reciter) metadata and ayah/chapter recitation audio.
/// Word-level learning content remains in the versioned curriculum manifest.
class QuranAudioService {
  static const _base = 'https://api.quran.com/api/v4';

  /// A small curated list of well-known reciters (IDs from Quran.com API).
  static const curatedReciters = <Reciter>[
    Reciter(
      id: 7,
      name: 'Mishari Rashid al-Afasy',
      style: 'Murattal',
      chapterBase:
          'https://download.quranicaudio.com/qdc/mishari_al_afasy/murattal',
      everyAyahFolder: 'Alafasy_128kbps',
    ),
    Reciter(
      id: 2,
      name: 'AbdulBaset AbdulSamad',
      style: 'Murattal',
      chapterBase: 'https://download.quranicaudio.com/qdc/abdul_baset/murattal',
      everyAyahFolder: 'Abdul_Basit_Murattal_192kbps',
    ),
    Reciter(
      id: 3,
      name: 'Abdur-Rahman as-Sudais',
      style: 'Murattal',
      chapterBase: 'https://download.quranicaudio.com/qdc/abdurrahmaan_as_sudais/murattal',
      everyAyahFolder: 'Abdurrahmaan_As-Sudais_192kbps',
    ),
    Reciter(
      id: 6,
      name: 'Mahmoud Khalil Al-Husary',
      style: 'Murattal',
      chapterBase:
          'https://download.quranicaudio.com/qdc/khalil_al_husary/murattal',
      everyAyahFolder: 'Husary_128kbps',
    ),
    Reciter(
      id: 4,
      name: 'Abu Bakr al-Shatri',
      style: 'Murattal',
      chapterBase:
          'https://download.quranicaudio.com/qdc/abu_bakr_al_shatri/murattal',
      everyAyahFolder: 'Abu_Bakr_Ash-Shaatree_128kbps',
    ),
  ];

  /// Fetch reciters from Quran.com API (online metadata). Falls back to curated.
  Future<List<Reciter>> fetchReciters() async {
    try {
      final uri = Uri.parse('$_base/resources/recitations?language=en');
      final res = await http.get(uri).timeout(const Duration(seconds: 8));
      if (res.statusCode != 200) {
        return curatedReciters;
      }
      final json = jsonDecode(res.body) as Map<String, dynamic>;
      final list = (json['recitations'] as List<dynamic>? ?? [])
          .map((e) => Reciter.fromJson(e as Map<String, dynamic>))
          .where((r) => r.id > 0 && r.name.isNotEmpty)
          .toList();
      if (list.isEmpty) {
        return curatedReciters;
      }
      final curatedIds = curatedReciters.map((r) => r.id).toSet();
      final rest = list.where((r) => !curatedIds.contains(r.id)).toList();
      final mergedCurated = curatedReciters.map((c) {
        final api = list
            .where((r) => r.id == c.id)
            .cast<Reciter?>()
            .firstWhere((_) => true, orElse: () => null);
        return api == null
            ? c
            : c.copyWith(name: api.name, style: api.style ?? c.style);
      }).toList();
      return [...mergedCurated, ...rest];
    } catch (_) {
      return curatedReciters;
    }
  }

  /// Returns a chapter audio URL for the given reciter and surah.
  Future<String?> fetchChapterAudioUrl({
    required int reciterId,
    required int surah,
  }) async {
    try {
      final uri = Uri.parse('$_base/chapter_recitations/$reciterId/$surah');
      final res = await http.get(uri).timeout(const Duration(seconds: 8));
      if (res.statusCode != 200) {
        return fallbackChapterUrl(surah, reciterId: reciterId);
      }
      final json = jsonDecode(res.body) as Map<String, dynamic>;
      final file = json['audio_file'] as Map<String, dynamic>?;
      final url = file?['audio_url'] as String?;
      if (url == null || url.isEmpty) {
        return fallbackChapterUrl(surah, reciterId: reciterId);
      }
      if (url.startsWith('http')) {
        return url;
      }
      return 'https://audio.qurancdn.com/$url';
    } catch (_) {
      return fallbackChapterUrl(surah, reciterId: reciterId);
    }
  }

  /// Direct QuranicAudio CDN URL (no API call). Good offline-known fallback.
  static String fallbackChapterUrl(int surah, {int reciterId = 7}) {
    final reciter =
        curatedReciters
            .where((r) => r.id == reciterId)
            .cast<Reciter?>()
            .firstWhere((_) => true, orElse: () => null) ??
        curatedReciters.first;
    final base = reciter.chapterBase ?? curatedReciters.first.chapterBase!;
    return '$base/$surah.mp3';
  }

  /// Verse-by-verse audio from everyayah (public per-ayah mp3s).
  /// Format: https://everyayah.com/data/Alafasy_128kbps/001001.mp3
  static String everyAyahUrl({
    required int surah,
    required int ayah,
    int reciterId = 7,
  }) {
    final reciter =
        curatedReciters
            .where((r) => r.id == reciterId)
            .cast<Reciter?>()
            .firstWhere((_) => true, orElse: () => null) ??
        curatedReciters.first;
    final folder =
        reciter.everyAyahFolder ?? curatedReciters.first.everyAyahFolder!;
    final s = surah.toString().padLeft(3, '0');
    final a = ayah.toString().padLeft(3, '0');
    return 'https://everyayah.com/data/$folder/$s$a.mp3';
  }
}

class Reciter {
  final int id;
  final String name;
  final String? style;
  final String? chapterBase;
  final String? everyAyahFolder;

  const Reciter({
    required this.id,
    required this.name,
    this.style,
    this.chapterBase,
    this.everyAyahFolder,
  });

  factory Reciter.fromJson(Map<String, dynamic> json) {
    final translated = json['translated_name'] as Map<String, dynamic>?;
    final translatedName = translated?['name'] as String?;
    final id = (json['id'] as num?)?.toInt() ?? 0;
    final curated = curatedFor(id);
    return Reciter(
      id: id,
      name: (translatedName != null && translatedName.isNotEmpty)
          ? translatedName
          : (json['reciter_name'] as String? ?? 'Unknown'),
      style: json['style'] as String?,
      chapterBase: curated?.chapterBase,
      everyAyahFolder: curated?.everyAyahFolder,
    );
  }

  static Reciter? curatedFor(int id) {
    for (final r in QuranAudioService.curatedReciters) {
      if (r.id == id) return r;
    }
    return null;
  }

  Reciter copyWith({String? name, String? style}) => Reciter(
    id: id,
    name: name ?? this.name,
    style: style ?? this.style,
    chapterBase: chapterBase,
    everyAyahFolder: everyAyahFolder,
  );

  String get label => style == null || style!.isEmpty ? name : '$name ($style)';
}
