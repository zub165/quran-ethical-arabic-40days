import 'dart:convert';

import 'package:http/http.dart' as http;

/// Online Quran metadata/audio via Quran.com API (api.quran.com).
///
/// Used for Qari (reciter) metadata and ayah/chapter recitation audio.
/// Word-level learning content remains in the versioned curriculum manifest.
class QuranAudioService {
  static const _base = 'https://api.quran.com/api/v4';
  static const _headers = {
    'User-Agent': 'QuranEthicalArabic/1.0 (https://zub165.github.io/quran-ethical-arabic-40days/)',
    'Accept': 'application/json',
  };

  /// Quran.com recitation IDs with matching EveryAyah folders.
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
      id: 1,
      name: 'AbdulBaset AbdulSamad',
      style: 'Mujawwad',
      everyAyahFolder: 'Abdul_Basit_Mujawwad_128kbps',
    ),
    Reciter(
      id: 3,
      name: 'Abdur-Rahman as-Sudais',
      style: 'Murattal',
      chapterBase:
          'https://download.quranicaudio.com/qdc/abdurrahmaan_as_sudais/murattal',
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
      id: 12,
      name: 'Mahmoud Khalil Al-Husary',
      style: 'Muallim',
      everyAyahFolder: 'Husary_Muallim_128kbps',
    ),
    Reciter(
      id: 4,
      name: 'Abu Bakr al-Shatri',
      style: 'Murattal',
      chapterBase:
          'https://download.quranicaudio.com/qdc/abu_bakr_al_shatri/murattal',
      everyAyahFolder: 'Abu_Bakr_Ash-Shaatree_128kbps',
    ),
    Reciter(
      id: 5,
      name: 'Hani ar-Rifai',
      style: 'Murattal',
      everyAyahFolder: 'Hani_Rifai_192kbps',
    ),
    Reciter(
      id: 9,
      name: 'Mohamed Siddiq al-Minshawi',
      style: 'Murattal',
      everyAyahFolder: 'Minshawy_Murattal_128kbps',
    ),
    Reciter(
      id: 8,
      name: 'Mohamed Siddiq al-Minshawi',
      style: 'Mujawwad',
      everyAyahFolder: 'Minshawy_Mujawwad_192kbps',
    ),
    Reciter(
      id: 10,
      name: 'Sa`ud ash-Shuraym',
      style: 'Murattal',
      everyAyahFolder: 'Saood_ash-Shuraym_128kbps',
    ),
    Reciter(
      id: 11,
      name: 'Mohamed al-Tablawi',
      style: 'Murattal',
      everyAyahFolder: 'Mohammad_al_Tablaway_128kbps',
    ),
  ];

  /// Fetch reciter names from Quran.com, keeping only reciters we can play.
  Future<List<Reciter>> fetchReciters() async {
    try {
      final uri = Uri.parse('$_base/resources/recitations?language=en');
      final res = await http
          .get(uri, headers: _headers)
          .timeout(const Duration(seconds: 8));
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
      return curatedReciters.map((c) {
        final api = list.where((r) => r.id == c.id);
        if (api.isEmpty) return c;
        final match = api.first;
        return c.copyWith(name: match.name, style: match.style ?? c.style);
      }).toList();
    } catch (_) {
      return curatedReciters;
    }
  }

  /// Verse audio for the selected reciter. Prefers Quran.com, then EveryAyah.
  Future<String> fetchVerseAudioUrl({
    required int reciterId,
    required int surah,
    required int ayah,
  }) async {
    try {
      final uri = Uri.parse(
        '$_base/recitations/$reciterId/by_ayah/$surah:$ayah',
      );
      final res = await http
          .get(uri, headers: _headers)
          .timeout(const Duration(seconds: 8));
      if (res.statusCode == 200) {
        final json = jsonDecode(res.body) as Map<String, dynamic>;
        final files = json['audio_files'] as List<dynamic>? ?? [];
        if (files.isNotEmpty) {
          final raw = (files.first as Map<String, dynamic>)['url'] as String?;
          final resolved = resolveAudioUrl(raw);
          if (resolved != null) return resolved;
        }
      }
    } catch (_) {
      // Fall through to the public EveryAyah file for this reciter.
    }
    return everyAyahUrl(surah: surah, ayah: ayah, reciterId: reciterId);
  }

  static String? resolveAudioUrl(String? raw) {
    if (raw == null || raw.isEmpty) return null;
    if (raw.startsWith('https://') || raw.startsWith('http://')) return raw;
    if (raw.startsWith('//')) return 'https:$raw';
    return 'https://verses.quran.com/$raw';
  }

  /// Returns a chapter audio URL for the given reciter and surah.
  Future<String?> fetchChapterAudioUrl({
    required int reciterId,
    required int surah,
  }) async {
    try {
      final uri = Uri.parse('$_base/chapter_recitations/$reciterId/$surah');
      final res = await http
          .get(uri, headers: _headers)
          .timeout(const Duration(seconds: 8));
      if (res.statusCode != 200) {
        return fallbackChapterUrl(surah, reciterId: reciterId);
      }
      final json = jsonDecode(res.body) as Map<String, dynamic>;
      final file = json['audio_file'] as Map<String, dynamic>?;
      final url = file?['audio_url'] as String?;
      final resolved = resolveAudioUrl(url);
      if (resolved == null) {
        return fallbackChapterUrl(surah, reciterId: reciterId);
      }
      return resolved;
    } catch (_) {
      return fallbackChapterUrl(surah, reciterId: reciterId);
    }
  }

  /// Direct QuranicAudio CDN URL (no API call). Good offline-known fallback.
  static String fallbackChapterUrl(int surah, {int reciterId = 7}) {
    final reciter = reciterById(reciterId);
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
    final reciter = reciterById(reciterId);
    final folder =
        reciter.everyAyahFolder ?? curatedReciters.first.everyAyahFolder!;
    final s = surah.toString().padLeft(3, '0');
    final a = ayah.toString().padLeft(3, '0');
    return 'https://everyayah.com/data/$folder/$s$a.mp3';
  }

  static Reciter reciterById(int reciterId) {
    for (final reciter in curatedReciters) {
      if (reciter.id == reciterId) return reciter;
    }
    return curatedReciters.first;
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
