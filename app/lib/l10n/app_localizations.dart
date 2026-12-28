import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';

class AppLocalizations {
  final Locale locale;
  const AppLocalizations(this.locale);

  static const supportedLocales = <Locale>[
    Locale('en'),
    Locale('es'),
    Locale('fr'),
    Locale('de'),
    Locale('it'),
    Locale('pt'),
    Locale('ru'),
    Locale('ar'),
    Locale('hi'),
    Locale('zh'),
    Locale('ja'),
    Locale('ko'),
    Locale('tr'),
    Locale('ur'),
    Locale('bn'),
  ];

  static const languageLabels = <String, String>{
    'en': 'English',
    'es': 'Español',
    'fr': 'Français',
    'de': 'Deutsch',
    'it': 'Italiano',
    'pt': 'Português',
    'ru': 'Русский',
    'ar': 'العربية',
    'hi': 'हिन्दी',
    'zh': '中文',
    'ja': '日本語',
    'ko': '한국어',
    'tr': 'Türkçe',
    'ur': 'اردو',
    'bn': 'বাংলা',
  };

  static const delegates = <LocalizationsDelegate<dynamic>>[
    AppLocalizationsDelegate(),
    GlobalMaterialLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
  ];

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations) ??
        const AppLocalizations(Locale('en'));
  }

  String t(String key) {
    final table = _strings[locale.languageCode] ?? _strings['en']!;
    return table[key] ?? _strings['en']![key] ?? key;
  }

  String get settings => t('settings');
  String get appearance => t('appearance');
  String get selectTheme => t('selectTheme');
  String get selectLanguage => t('selectLanguage');
  String get privacy => t('privacy');
  String get support => t('support');
  String get deleteData => t('deleteData');
  String get qari => t('qari');
  String get progress => t('progress');
  String get legal => t('legal');
}

class AppLocalizationsDelegate extends LocalizationsDelegate<AppLocalizations> {
  const AppLocalizationsDelegate();

  @override
  bool isSupported(Locale locale) => AppLocalizations.supportedLocales.any(
    (item) => item.languageCode == locale.languageCode,
  );

  @override
  Future<AppLocalizations> load(Locale locale) async =>
      AppLocalizations(locale);

  @override
  bool shouldReload(covariant LocalizationsDelegate<AppLocalizations> old) =>
      false;
}

const _strings = <String, Map<String, String>>{
  'en': {
    'settings': 'Settings',
    'appearance': 'Appearance',
    'selectTheme': 'Select a theme',
    'selectLanguage': 'Select a language',
    'privacy': 'Privacy policy',
    'support': 'Support',
    'deleteData': 'Delete local data',
    'qari': 'Qari',
    'progress': 'Progress',
    'legal': 'Legal & support',
  },
  'es': {
    'settings': 'Ajustes',
    'appearance': 'Apariencia',
    'selectTheme': 'Elige un tema',
    'selectLanguage': 'Elige un idioma',
    'privacy': 'Política de privacidad',
    'support': 'Soporte',
    'deleteData': 'Borrar datos locales',
    'qari': 'Recitador',
    'progress': 'Progreso',
    'legal': 'Legal y soporte',
  },
  'fr': {
    'settings': 'Réglages',
    'appearance': 'Apparence',
    'selectTheme': 'Choisir un thème',
    'selectLanguage': 'Choisir une langue',
    'privacy': 'Politique de confidentialité',
    'support': 'Assistance',
    'deleteData': 'Effacer les données locales',
    'qari': 'Récitateur',
    'progress': 'Progression',
    'legal': 'Mentions et assistance',
  },
  'de': {
    'settings': 'Einstellungen',
    'appearance': 'Darstellung',
    'selectTheme': 'Thema wählen',
    'selectLanguage': 'Sprache wählen',
    'privacy': 'Datenschutz',
    'support': 'Support',
    'deleteData': 'Lokale Daten löschen',
    'qari': 'Rezitator',
    'progress': 'Fortschritt',
    'legal': 'Rechtliches und Support',
  },
  'it': {
    'settings': 'Impostazioni',
    'appearance': 'Aspetto',
    'selectTheme': 'Scegli un tema',
    'selectLanguage': 'Scegli una lingua',
    'privacy': 'Informativa privacy',
    'support': 'Supporto',
    'deleteData': 'Elimina dati locali',
    'qari': 'Recitatore',
    'progress': 'Progressi',
    'legal': 'Note legali e supporto',
  },
  'pt': {
    'settings': 'Definições',
    'appearance': 'Aparência',
    'selectTheme': 'Escolher um tema',
    'selectLanguage': 'Escolher um idioma',
    'privacy': 'Política de privacidade',
    'support': 'Suporte',
    'deleteData': 'Apagar dados locais',
    'qari': 'Recitador',
    'progress': 'Progresso',
    'legal': 'Legal e suporte',
  },
  'ru': {
    'settings': 'Настройки',
    'appearance': 'Оформление',
    'selectTheme': 'Выберите тему',
    'selectLanguage': 'Выберите язык',
    'privacy': 'Политика конфиденциальности',
    'support': 'Поддержка',
    'deleteData': 'Удалить локальные данные',
    'qari': 'Чтец',
    'progress': 'Прогресс',
    'legal': 'Правовая информация',
  },
  'ar': {
    'settings': 'الإعدادات',
    'appearance': 'المظهر',
    'selectTheme': 'اختر سمة',
    'selectLanguage': 'اختر لغة',
    'privacy': 'سياسة الخصوصية',
    'support': 'الدعم',
    'deleteData': 'حذف البيانات المحلية',
    'qari': 'القارئ',
    'progress': 'التقدم',
    'legal': 'القانونية والدعم',
  },
  'hi': {
    'settings': 'सेटिंग्स',
    'appearance': 'दिखावट',
    'selectTheme': 'थीम चुनें',
    'selectLanguage': 'भाषा चुनें',
    'privacy': 'गोपनीयता नीति',
    'support': 'सहायता',
    'deleteData': 'स्थानीय डेटा हटाएँ',
    'qari': 'क़ारी',
    'progress': 'प्रगति',
    'legal': 'कानूनी और सहायता',
  },
  'zh': {
    'settings': '设置',
    'appearance': '外观',
    'selectTheme': '选择主题',
    'selectLanguage': '选择语言',
    'privacy': '隐私政策',
    'support': '支持',
    'deleteData': '删除本地数据',
    'qari': '诵读者',
    'progress': '进度',
    'legal': '法律与支持',
  },
  'ja': {
    'settings': '設定',
    'appearance': '外観',
    'selectTheme': 'テーマを選ぶ',
    'selectLanguage': '言語を選ぶ',
    'privacy': 'プライバシーポリシー',
    'support': 'サポート',
    'deleteData': '端末データを削除',
    'qari': '朗誦者',
    'progress': '進捗',
    'legal': '法務とサポート',
  },
  'ko': {
    'settings': '설정',
    'appearance': '모양',
    'selectTheme': '테마 선택',
    'selectLanguage': '언어 선택',
    'privacy': '개인정보 처리방침',
    'support': '지원',
    'deleteData': '로컬 데이터 삭제',
    'qari': '낭송자',
    'progress': '진행',
    'legal': '법적 고지 및 지원',
  },
  'tr': {
    'settings': 'Ayarlar',
    'appearance': 'Görünüm',
    'selectTheme': 'Tema seç',
    'selectLanguage': 'Dil seç',
    'privacy': 'Gizlilik politikası',
    'support': 'Destek',
    'deleteData': 'Yerel verileri sil',
    'qari': 'Kari',
    'progress': 'İlerleme',
    'legal': 'Yasal ve destek',
  },
  'ur': {
    'settings': 'ترتیبات',
    'appearance': 'ظاہری شکل',
    'selectTheme': 'تھیم منتخب کریں',
    'selectLanguage': 'زبان منتخب کریں',
    'privacy': 'رازداری کی پالیسی',
    'support': 'معاونت',
    'deleteData': 'مقامی ڈیٹا حذف کریں',
    'qari': 'قاری',
    'progress': 'پیش رفت',
    'legal': 'قانونی اور معاونت',
  },
  'bn': {
    'settings': 'সেটিংস',
    'appearance': 'চেহারা',
    'selectTheme': 'থিম বেছে নিন',
    'selectLanguage': 'ভাষা বেছে নিন',
    'privacy': 'গোপনীয়তা নীতি',
    'support': 'সহায়তা',
    'deleteData': 'স্থানীয় ডেটা মুছুন',
    'qari': 'ক্বারী',
    'progress': 'অগ্রগতি',
    'legal': 'আইনি ও সহায়তা',
  },
};
