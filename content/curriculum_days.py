"""Day metadata and lemma rows for days 4-40.

Each word row is:
(id, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exampleGloss, refs, rank[, tier])
"""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

DAYS_META = {
    2: {
        "theme": "Speech ethics and truth",
        "title": "Do Not Mix Truth with Falsehood",
        "ayah": "2:42",
        "output": "Read 25 words; review Day 1; write and speak about truth",
        "trace": ["w_batil", "w_katama", "w_sadiq", "w_sidq", "w_salam"],
        "prompt": "Write a short sentence using حَقّ or بَاطِل.",
        "model": "لَا أَكْتُمُ الْحَقَّ.",
        "phrases": [
            ("لَا أَلْبِسُ الْحَقَّ بِالْبَاطِلِ.", "la albis al-haqqa bil-batil", "I do not mix truth with falsehood."),
            ("أَقُولُ الصِّدْقَ.", "aqulu as-sidq", "I speak truthfully."),
            ("السَّلَامُ عَلَيْكُمْ.", "as-salamu alaykum", "Peace be upon you."),
        ],
    },
    3: {
        "theme": "Speech ethics and truth",
        "title": "Speak a Just Word",
        "ayah": "4:9",
        "output": "Practice just speech; write one careful sentence",
        "trace": ["w_sadid", "w_yatim", "w_qist", "w_mizan", "w_mal"],
        "prompt": "Write a sentence using سَدِيد or عَدْل.",
        "model": "أَقُولُ قَوْلًا سَدِيدًا.",
        "phrases": [
            ("قُولُوا قَوْلًا سَدِيدًا.", "qulu qawlan sadidan", "Speak a right, straight word."),
            ("أَحْفَظُ حَقَّ الْيَتِيمِ.", "ahfazu haqq al-yatim", "I protect the orphan's right."),
            ("الْمِيزَانُ بِالْقِسْطِ.", "al-mizan bil-qist", "The scale is with fairness."),
        ],
    },
}


def meta(day, theme, title, ayah, output, trace, prompt, model, phrases):
    DAYS_META[day] = {
        "theme": theme,
        "title": title,
        "ayah": ayah,
        "output": output,
        "trace": trace,
        "prompt": prompt,
        "model": model,
        "phrases": phrases,
    }


def bank(rows):
    return rows


EXTRA_WORDS = {}

# Day 4
EXTRA_WORDS[4] = [
    ("w_ibad", "عِبَاد", "عباد", "ع ب د", "فِعَال", "noun", "humility", "servants", "Servants of Allah.", "قُلْ لِعِبَادِي.", "Tell My servants.", ["17:53"], 22),
    ("w_ahsan", "أَحْسَن", "احسن", "ح س ن", "أَفْعَل", "adjective", "speech", "best; better", "The better or most excellent.", "يَقُولُوا الَّتِي هِيَ أَحْسَنُ.", "Let them say what is best.", ["17:53"], 50, "production"),
    ("w_shaytan", "شَيْطَان", "شيطان", "ش ط ن", "فَيْعَال", "noun", "speech", "Satan", "The one who incites evil.", "إِنَّ الشَّيْطَانَ لِلْإِنْسَانِ عَدُوٌّ مُبِينٌ.", "Indeed Satan is a clear enemy to man.", ["12:5"], 60),
    ("w_nazagha", "نَزَغَ", "نزغ", "ن ز غ", "فَعَلَ", "verb", "speech", "he sowed discord", "To incite conflict.", "يَنْزَغُ بَيْنَهُمْ.", "He sows discord among them.", ["17:53"], 178),
    ("w_bayna", "بَيْنَ", "بين", "—", "—", "particle", "community", "between", "Between parties.", "فَأَصْلِحُوا بَيْنَ أَخَوَيْكُمْ.", "Make peace between your brothers.", ["49:10"], 14),
    ("w_aduww", "عَدُوّ", "عدو", "ع د و", "فَعُول", "noun", "speech", "enemy", "An enemy.", "عَدُوٌّ مُبِينٌ.", "A clear enemy.", ["17:53"], 70),
    ("w_mubin", "مُبِين", "مبين", "ب ي ن", "مُفْعِل", "adjective", "truth", "clear", "Clear and unmistakable.", "بَلَاغٌ مُبِينٌ.", "A clear conveyance.", ["16:35"], 55),
    ("w_rabbukum", "رَبُّكُمْ", "ربكم", "ر ب ب", "فَعْل", "noun", "truth", "your Lord", "Your Lord, addressing a group.", "رَبُّكُمْ أَعْلَمُ بِكُمْ.", "Your Lord knows you best.", ["17:54"], 6),
    ("w_a3lam", "أَعْلَم", "اعلم", "ع ل م", "أَفْعَل", "adjective", "truth", "more knowing", "Knows better.", "اللَّهُ أَعْلَمُ.", "Allah knows best.", ["17:54"], 24),
    ("w_in_if", "إِنْ", "ان", "—", "—", "particle", "truth", "if", "If; a condition.", "إِنْ شَاءَ اللَّهُ.", "If Allah wills.", ["18:24"], 4),
    ("w_shaa", "شَاءَ", "شاء", "ش ي أ", "فَعَلَ", "verb", "trust", "He willed", "To will.", "مَا شَاءَ اللَّهُ.", "What Allah willed.", ["18:39"], 25),
    ("w_rahima", "رَحِمَ", "رحم", "ر ح م", "فَعِلَ", "verb", "mercy", "he had mercy", "To show mercy.", "يَرْحَمُ اللَّهُ مَنْ يَرْحَمُ.", "Allah has mercy on the one who has mercy.", ["17:54"], 48),
    ("w_adhab", "عَذَاب", "عذاب", "ع ذ ب", "فَعَال", "noun", "accountability", "punishment", "Punishment or torment.", "عَذَابٌ أَلِيمٌ.", "A painful punishment.", ["2:10"], 80),
    ("w_arsala", "أَرْسَلَ", "ارسل", "ر س ل", "أَفْعَلَ", "verb", "truth", "he sent", "To send.", "أَرْسَلَ رَسُولَهُ.", "He sent His messenger.", ["9:33"], 30),
    ("w_faddala", "فَضَّلَ", "فضل", "ف ض ل", "فَعَّلَ", "verb", "humility", "he favored", "To prefer or raise in rank.", "فَضَّلَ اللَّهُ بَعْضَكُمْ.", "Allah favored some of you.", ["16:71"], 81),
    ("w_nabi", "نَبِيّ", "نبي", "ن ب أ", "فَعِيل", "noun", "truth", "prophet", "A prophet.", "النَّبِيُّ أَوْلَىٰ بِالْمُؤْمِنِينَ.", "The Prophet is closer to the believers.", ["33:6"], 40),
    ("w_rasul", "رَسُول", "رسول", "ر س ل", "فَعُول", "noun", "truth", "messenger", "A messenger.", "مُحَمَّدٌ رَسُولُ اللَّهِ.", "Muhammad is the Messenger of Allah.", ["48:29"], 19),
    ("w_zabur", "زَبُور", "زبور", "ز ب ر", "فَعُول", "noun", "truth", "Zabur; scripture", "The scripture given to Dawud.", "وَآتَيْنَا دَاوُودَ زَبُورًا.", "And We gave Dawud the Zabur.", ["17:55"], 179),
    ("w_qul", "قُلْ", "قل", "ق و ل", "افْعَل", "verb", "speech", "say!", "Command: say.", "قُلْ هُوَ اللَّهُ أَحَدٌ.", "Say: He is Allah, One.", ["112:1"], 3, "production"),
    ("w_allati", "الَّتِي", "التي", "—", "—", "pronoun", "speech", "that which (f.)", "Which / that, feminine.", "الْكَلِمَةُ الَّتِي هِيَ أَحْسَنُ.", "The word that is best.", ["17:53"], 12),
    ("w_hiya", "هِيَ", "هي", "—", "—", "pronoun", "speech", "she; it", "She or it.", "هِيَ أَحْسَنُ.", "It is better.", ["17:53"], 9),
    ("w_inna", "إِنَّ", "ان", "—", "—", "particle", "truth", "indeed", "Indeed; surely.", "إِنَّ اللَّهَ غَفُورٌ رَحِيمٌ.", "Indeed Allah is Forgiving, Merciful.", ["2:173"], 7),
    ("w_kana", "كَانَ", "كان", "ك و ن", "فَعَلَ", "verb", "truth", "was", "Was; is (in many Quranic usages).", "كَانَ اللَّهُ عَلِيمًا حَكِيمًا.", "Allah is Knowing, Wise.", ["4:17"], 16),
    ("w_alladhina", "الَّذِينَ", "الذين", "—", "—", "pronoun", "truth", "those who", "Those who.", "الَّذِينَ آمَنُوا.", "Those who believe.", ["2:3"], 2),
    ("w_amanu", "آمَنُوا", "امنوا", "أ م ن", "أَفْعَلُوا", "verb", "truth", "they believed", "They believed.", "يَا أَيُّهَا الَّذِينَ آمَنُوا.", "O you who believe.", ["2:104"], 1, "production"),
]
meta(4, "Speech ethics and truth", "Say What Is Best", "17:53",
     "Listen, read, then speak 3 phrases about better speech",
     ["w_ahsan", "w_qul", "w_rasul", "w_mubin", "w_salam"],
     "Write a sentence using أَحْسَن or قُلْ.",
     "أَقُولُ الَّتِي هِيَ أَحْسَنُ.",
     [("قُولُوا الَّتِي هِيَ أَحْسَنُ.", "qulu allati hiya ahsan", "Say that which is best."),
      ("الشَّيْطَانُ عَدُوٌّ مُبِينٌ.", "ash-shaytanu aduwwun mubin", "Satan is a clear enemy."),
      ("رَبِّي أَعْلَمُ.", "rabbi a'lam", "My Lord knows best.")])

# Days 5-40 are filled by curriculum_days_rest.py
from curriculum_days_rest import fill  # noqa: E402

fill(DAYS_META, EXTRA_WORDS, meta)
