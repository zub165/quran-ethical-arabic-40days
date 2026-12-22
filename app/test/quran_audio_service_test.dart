import 'package:flutter_test/flutter_test.dart';
import 'package:quran_ethical_arabic/shared/services/quran_audio_service.dart';

void main() {
  test('everyAyahUrl builds expected URL', () {
    final url = QuranAudioService.everyAyahUrl(surah: 33, ayah: 70, reciterId: 7);
    expect(url, 'https://everyayah.com/data/Alafasy_128kbps/033070.mp3');
  });

  test('fallbackChapterUrl builds expected URL', () {
    final url = QuranAudioService.fallbackChapterUrl(33, reciterId: 7);
    expect(url, 'https://download.quranicaudio.com/qdc/mishari_al_afasy/murattal/33.mp3');
  });
}
