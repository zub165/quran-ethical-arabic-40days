import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/shared/services/quran_audio_service.dart';

void main() {
  test('everyAyahUrl builds expected URL', () {
    final url = QuranAudioService.everyAyahUrl(surah: 33, ayah: 70, reciterId: 7);
    expect(url, 'https://everyayah.com/data/Alafasy_128kbps/033070.mp3');
  });

  test('changing reciter changes the EveryAyah folder', () {
    expect(
      QuranAudioService.everyAyahUrl(surah: 2, ayah: 42, reciterId: 2),
      'https://everyayah.com/data/Abdul_Basit_Murattal_192kbps/002042.mp3',
    );
    expect(
      QuranAudioService.everyAyahUrl(surah: 2, ayah: 42, reciterId: 9),
      'https://everyayah.com/data/Minshawy_Murattal_128kbps/002042.mp3',
    );
    expect(
      QuranAudioService.everyAyahUrl(surah: 2, ayah: 42, reciterId: 1),
      isNot(QuranAudioService.everyAyahUrl(surah: 2, ayah: 42, reciterId: 7)),
    );
  });

  test('resolveAudioUrl handles Quran.com relative and protocol-relative paths', () {
    expect(
      QuranAudioService.resolveAudioUrl('Alafasy/mp3/002042.mp3'),
      'https://verses.quran.com/Alafasy/mp3/002042.mp3',
    );
    expect(
      QuranAudioService.resolveAudioUrl(
        '//mirrors.quranicaudio.com/everyayah/Husary_64kbps/002042.mp3',
      ),
      'https://mirrors.quranicaudio.com/everyayah/Husary_64kbps/002042.mp3',
    );
  });

  test('fallbackChapterUrl builds expected URL', () {
    final url = QuranAudioService.fallbackChapterUrl(33, reciterId: 7);
    expect(url, 'https://download.quranicaudio.com/qdc/mishari_al_afasy/murattal/33.mp3');
  });
}
