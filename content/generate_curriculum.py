#!/usr/bin/env python3
"""Build the bundled 40-day Quranic Arabic curriculum.

Lexical cards use standard high-frequency Quran glosses.
Every generated card remains reviewed: false until a scholar signs off.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
REPO = ROOT.parent
AYAH_PATH = ROOT / "source" / "ayahs40.json"
DAY1_WORDS = ROOT / "packs" / "day1" / "words.json"
DAY1_LESSON = ROOT / "packs" / "day1" / "lesson_day1.json"
OUT_PACK = ROOT / "packs" / "forty"
ASSET_ROOT = REPO / "app" / "assets" / "content"

HARAKAT = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")


def bare(text: str) -> str:
    t = HARAKAT.sub("", text or "")
    t = (
        t.replace("ٱ", "ا")
        .replace("أ", "ا")
        .replace("إ", "ا")
        .replace("آ", "ا")
        .replace("ة", "ه")
        .replace("ى", "ي")
        .replace("ؤ", "و")
        .replace("ئ", "ي")
        .replace("ـ", "")
        .replace(" ", "")
    )
    if t.startswith("ال"):
        t = t[2:]
    return t


def word(
    id_: str,
    lemma: str,
    imlaei: str,
    root: str,
    pattern: str,
    pos: str,
    theme: str,
    gloss: str,
    meaning: str,
    example: str,
    example_gloss: str,
    refs: list[str],
    rank: int,
    tier: str = "recognition",
) -> dict:
    return {
        "id": id_,
        "lemma": lemma,
        "lemmaImlaei": imlaei,
        "root": root,
        "pattern": pattern,
        "pos": pos,
        "ethicsTheme": theme,
        "frequencyRank": rank,
        "quranRefs": refs,
        "gloss": gloss,
        "simpleMeaning": meaning,
        "note": f"Recognize {lemma} ({gloss}) in Quranic Arabic, then use it carefully in speech and writing.",
        "audio": f"audio/words/{id_}.mp3",
        "writingModel": lemma,
        "speakPrompt": example,
        "exampleSentence": example,
        "exampleSentenceTranslit": "",
        "exampleSentenceGloss": example_gloss,
        "productionTier": tier,
        "reviewed": False,
    }


def T(*row):
    """Compact tuple -> word dict. Last field may be production tier."""
    tier = "recognition"
    if row[-1] in ("production", "recognition"):
        *row, tier = row
    id_, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exg, refs, rank = row
    return word(id_, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exg, refs, rank, tier)


# Days 2-40: 25 lemmas each. Day 1 reuses the existing reviewed-pending pack.
CATALOG: dict[int, list] = {}

CATALOG[2] = [
    T("w_labasa", "لَبَسَ", "لبس", "ل ب س", "فَعَلَ", "verb", "truth", "he mixed", "To mix or confuse one thing with another.", "لَا تَلْبِسُوا الْحَقَّ بِالْبَاطِلِ.", "Do not mix truth with falsehood.", ["2:42"], 130, "production"),
    T("w_batil", "بَاطِل", "باطل", "ب ط ل", "فَاعِل", "noun", "truth", "falsehood", "What is false or invalid.", "الْبَاطِلُ ضِدُّ الْحَقِّ.", "Falsehood is the opposite of truth.", ["2:42"], 131, "production"),
    T("w_katama", "كَتَمَ", "كتم", "ك ت م", "فَعَلَ", "verb", "truth", "he concealed", "To hide what should be known.", "لَا تَكْتُمُوا الْحَقَّ.", "Do not conceal the truth.", ["2:42"], 132, "production"),
    T("w_antum", "أَنْتُمْ", "انتم", "—", "—", "pronoun", "speech", "you (plural)", "You, addressing a group.", "أَنْتُمْ تَعْلَمُونَ.", "You know.", ["2:42"], 8),
    T("w_ta3lamun", "تَعْلَمُونَ", "تعلمون", "ع ل م", "تَفْعَلُون", "verb", "truth", "you know", "You (plural) know.", "وَأَنْتُمْ تَعْلَمُونَ.", "While you know.", ["2:42"], 21),
    T("w_sadiq", "صَادِق", "صادق", "ص د ق", "فَاعِل", "adjective", "truth", "truthful", "One who tells the truth.", "كُنْ صَادِقًا.", "Be truthful.", ["9:119"], 133, "production"),
    T("w_sidq", "صِدْق", "صدق", "ص د ق", "فِعْل", "noun", "truth", "truthfulness", "Honesty in speech and character.", "الصِّدْقُ نَجَاةٌ.", "Truthfulness is a rescue.", ["33:24"], 134, "production"),
    T("w_ifk", "إِفْك", "افك", "أ ف ك", "فِعْل", "noun", "truth", "slander", "A fabricated lie.", "هٰذَا إِفْكٌ.", "This is a slander.", ["24:12"], 135),
    T("w_kadhib", "كَذِب", "كذب", "ك ذ ب", "فَعِل", "noun", "truth", "lying", "False speech.", "اجْتَنِبُوا الْكَذِبَ.", "Avoid lying.", ["16:105"], 136, "production"),
    T("w_shahada", "شَهَادَة", "شهادة", "ش ه د", "فَعَالَة", "noun", "truth", "testimony", "Bearing witness.", "الشَّهَادَةُ أَمَانَةٌ.", "Testimony is a trust.", ["2:283"], 137),
    T("w_bayan", "بَيَان", "بيان", "ب ي ن", "فَعَال", "noun", "speech", "clear explanation", "Making meaning clear.", "هٰذَا بَيَانٌ لِلنَّاسِ.", "This is a clarification for people.", ["3:138"], 138),
    T("w_naba", "نَبَأ", "نبأ", "ن ب أ", "فَعَل", "noun", "truth", "news; tiding", "An important report.", "جَاءَكُمْ نَبَأٌ.", "News has come to you.", ["49:6"], 139),
    T("w_khabar", "خَبَر", "خبر", "خ ب ر", "فَعَل", "noun", "truth", "report", "Information about something.", "تَثَبَّتُوا مِنَ الْخَبَرِ.", "Verify the report.", ["49:6"], 140),
    T("w_hadith", "حَدِيث", "حديث", "ح د ث", "فَعِيل", "noun", "speech", "speech; account", "Something said or narrated.", "أَحْسَنُ الْحَدِيثِ كِتَابُ اللَّهِ.", "The best speech is the Book of Allah.", ["39:23"], 141),
    T("w_nida", "نِدَاء", "نداء", "ن د و", "فِعَال", "noun", "speech", "call", "Calling out.", "سَمِعَ النِّدَاءَ.", "He heard the call.", ["19:3"], 142),
    T("w_dua", "دُعَاء", "دعاء", "د ع و", "فُعَال", "noun", "speech", "supplication", "Calling upon Allah.", "الدُّعَاءُ عِبَادَةٌ.", "Supplication is worship.", ["2:186"], 143, "production"),
    T("w_salam", "سَلَام", "سلام", "س ل م", "فَعَال", "noun", "speech", "peace", "Peace and the greeting of peace.", "السَّلَامُ عَلَيْكُمْ.", "Peace be upon you.", ["6:54"], 144, "production"),
    T("w_tahiyya", "تَحِيَّة", "تحية", "ح ي ي", "تَفْعِلَة", "noun", "speech", "greeting", "A greeting.", "تَحِيَّتُهُمْ فِيهَا سَلَامٌ.", "Their greeting therein is peace.", ["14:23"], 145),
    T("w_jawab", "جَوَاب", "جواب", "ج و ب", "فَعَال", "noun", "speech", "answer", "A reply.", "هٰذَا جَوَابٌ صَادِقٌ.", "This is a truthful answer.", ["7:82"], 146),
    T("w_sual", "سُؤَال", "سؤال", "س أ ل", "فُعَال", "noun", "speech", "question", "Asking for information.", "اسْأَلُوا أَهْلَ الذِّكْرِ.", "Ask the people of knowledge.", ["16:43"], 147),
    T("w_fahima", "فَهِمَ", "فهم", "ف ه م", "فَعِلَ", "verb", "truth", "he understood", "To grasp meaning.", "فَهِمْنَاهَا سُلَيْمَانَ.", "We made Sulayman understand it.", ["21:79"], 148),
    T("w_fakkara", "تَفَكَّرَ", "تفكر", "ف ك ر", "تَفَعَّلَ", "verb", "truth", "he reflected", "To think carefully.", "لَعَلَّكُمْ تَتَفَكَّرُونَ.", "So that you may reflect.", ["2:219"], 149),
    T("w_dhakara", "ذَكَرَ", "ذكر", "ذ ك ر", "فَعَلَ", "verb", "truth", "he remembered", "To remember or mention.", "فَاذْكُرُونِي أَذْكُرْكُمْ.", "Remember Me; I will remember you.", ["2:152"], 150, "production"),
    T("w_nasiya", "نَسِيَ", "نسي", "ن س ي", "فَعِلَ", "verb", "truth", "he forgot", "To forget.", "رَبَّنَا لَا تُؤَاخِذْنَا إِنْ نَسِينَا.", "Our Lord, do not take us to task if we forget.", ["2:286"], 151),
    T("w_bayyana", "بَيَّنَ", "بين", "ب ي ن", "فَعَّلَ", "verb", "speech", "he made clear", "To explain clearly.", "كَذٰلِكَ يُبَيِّنُ اللَّهُ آيَاتِهِ.", "Thus Allah makes His signs clear.", ["2:187"], 152),
]

CATALOG[3] = [
    T("w_sadid", "سَدِيد", "سديد", "س د د", "فَعِيل", "adjective", "speech", "right; straight", "Speech that is correct and just.", "قُولُوا قَوْلًا سَدِيدًا.", "Speak a right, straight word.", ["4:9"], 153, "production"),
    T("w_yatim", "يَتِيم", "يتيم", "ي ت م", "فَعِيل", "noun", "justice", "orphan", "A child whose parent has died.", "فَأَمَّا الْيَتِيمَ فَلَا تَقْهَرْ.", "As for the orphan, do not oppress him.", ["93:9"], 154),
    T("w_daif", "ضَعِيف", "ضعيف", "ض ع ف", "فَعِيل", "adjective", "justice", "weak", "Lacking strength.", "خُلِقَ الْإِنْسَانُ ضَعِيفًا.", "The human was created weak.", ["4:28"], 155),
    T("w_khafa", "خَافَ", "خاف", "خ و ف", "فَعِلَ", "verb", "justice", "he feared", "To fear.", "وَلْيَخْشَ الَّذِينَ.", "Let those fear.", ["4:9"], 156),
    T("w_taraka", "تَرَكَ", "ترك", "ت ر ك", "فَعَلَ", "verb", "justice", "he left", "To leave behind.", "إِنْ تَرَكُوا.", "If they left.", ["4:9"], 157),
    T("w_dhurriyya", "ذُرِّيَّة", "ذرية", "ذ ر ر", "فُعْلِيَّة", "noun", "family", "offspring", "Children and descendants.", "ذُرِّيَّةً ضِعَافًا.", "Weak offspring.", ["4:9"], 158),
    T("w_layyin", "لَيِّن", "لين", "ل ي ن", "فَعِيل", "adjective", "speech", "gentle", "Soft and kind.", "قَوْلًا لَيِّنًا.", "A gentle word.", ["20:44"], 159, "production"),
    T("w_qist", "قِسْط", "قسط", "ق س ط", "فِعْل", "noun", "justice", "equity", "Fair dealing.", "كُونُوا قَوَّامِينَ بِالْقِسْطِ.", "Be persistently standing firm in equity.", ["4:135"], 160),
    T("w_mizan", "مِيزَان", "ميزان", "و ز ن", "مِفْعَال", "noun", "justice", "scale; balance", "A scale of measure or justice.", "وَأَقِيمُوا الْوَزْنَ بِالْقِسْطِ.", "Establish weight with equity.", ["55:9"], 161),
    T("w_wazn", "وَزْن", "وزن", "و ز ن", "فَعْل", "noun", "justice", "weight", "Weight or measure.", "وَالْوَزْنُ يَوْمَئِذٍ الْحَقُّ.", "The weighing that Day is the truth.", ["7:8"], 162),
    T("w_kayl", "كَيْل", "كيل", "ك ي ل", "فَعْل", "noun", "justice", "measure", "Measuring goods.", "أَوْفُوا الْكَيْلَ.", "Give full measure.", ["6:152"], 163),
    T("w_tatfif", "تَطْفِيف", "تطفيف", "ط ف ف", "تَفْعِيل", "noun", "justice", "shortchanging", "Giving less than due.", "وَيْلٌ لِلْمُطَفِّفِينَ.", "Woe to those who give short measure.", ["83:1"], 164),
    T("w_bay3", "بَيْع", "بيع", "ب ي ع", "فَعْل", "noun", "trust", "sale", "Buying and selling.", "وَأَحَلَّ اللَّهُ الْبَيْعَ.", "Allah has permitted trade.", ["2:275"], 165),
    T("w_riba", "رِبًا", "ربا", "ر ب و", "فِعَل", "noun", "justice", "usury", "Unlawful increase in lending.", "وَحَرَّمَ الرِّبَا.", "And He forbade usury.", ["2:275"], 166),
    T("w_tijara", "تِجَارَة", "تجارة", "ت ج ر", "فِعَالَة", "noun", "trust", "commerce", "Trade.", "تِجَارَةً عَنْ تَرَاضٍ.", "Trade by mutual consent.", ["4:29"], 167),
    T("w_rizq", "رِزْق", "رزق", "ر ز ق", "فِعْل", "noun", "gratitude", "provision", "What Allah provides.", "إِنَّ اللَّهَ هُوَ الرَّزَّاقُ.", "Indeed Allah is the Provider.", ["51:58"], 168),
    T("w_mal", "مَال", "مال", "م و ل", "فَعَل", "noun", "trust", "wealth", "Possessions.", "الْمَالُ وَالْبَنُونَ زِينَةُ.", "Wealth and children are adornment.", ["18:46"], 169),
    T("w_wasiyya", "وَصِيَّة", "وصية", "و ص ي", "فَعِيلَة", "noun", "trust", "bequest", "A will or instruction.", "كُتِبَ عَلَيْكُمُ الْوَصِيَّةُ.", "Bequest is prescribed for you.", ["2:180"], 170),
    T("w_wali", "وَلِيّ", "ولي", "و ل ي", "فَعِيل", "noun", "trust", "guardian; ally", "A protector or ally.", "اللَّهُ وَلِيُّ الَّذِينَ آمَنُوا.", "Allah is the ally of those who believe.", ["2:257"], 171),
    T("w_wakil", "وَكِيل", "وكيل", "و ك ل", "فَعِيل", "noun", "trust", "trustee", "One entrusted with affairs.", "وَنِعْمَ الْوَكِيلُ.", "And He is the best trustee.", ["3:173"], 172),
    T("w_masuliyya", "مَسْؤُولِيَّة", "مسؤولية", "س أ ل", "مَفْعُولِيَّة", "noun", "accountability", "responsibility", "Being answerable.", "كُلُّ نَفْسٍ مَسْؤُولَةٌ.", "Every soul is accountable.", ["74:38"], 173),
    T("w_hisab", "حِسَاب", "حساب", "ح س ب", "فِعَال", "noun", "accountability", "reckoning", "Calling to account.", "سَرِيعُ الْحِسَابِ.", "Swift in reckoning.", ["2:202"], 174),
    T("w_ajr", "أَجْر", "اجر", "أ ج ر", "فَعْل", "noun", "justice", "reward", "A due reward.", "أَجْرٌ عَظِيمٌ.", "A great reward.", ["3:179"], 175),
    T("w_haqq_due", "حَقّ", "حق", "ح ق ق", "فَعْل", "noun", "justice", "right; due", "A rightful claim. Review of Day 1.", "وَآتِ ذَا الْقُرْبَىٰ حَقَّهُ.", "Give the relative his right.", ["17:26"], 15),
    T("w_adl_review", "عَدْل", "عدل", "ع د ل", "فَعْل", "noun", "justice", "justice", "Justice and fairness. Review.", "إِنَّ اللَّهَ يَأْمُرُ بِالْعَدْلِ.", "Indeed Allah commands justice.", ["16:90"], 104),
]

# Continue catalog in CATALOG_REST to keep this generator complete.
from curriculum_days import EXTRA_WORDS  # noqa: E402

for day, rows in EXTRA_WORDS.items():
    CATALOG[day] = [T(*row) if not isinstance(row, dict) else row for row in rows]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def match_word_id(token: dict, words: list[dict]) -> str | None:
    token_bare = bare(token.get("textImlaei") or token.get("textUthmani") or "")
    if not token_bare:
        return None
    best = None
    best_len = 0
    for w in words:
        lemma_bare = bare(w.get("lemmaImlaei") or w["lemma"])
        if len(lemma_bare) < 3:
            continue
        if lemma_bare in token_bare and len(lemma_bare) > best_len:
            best = w["id"]
            best_len = len(lemma_bare)
    return best


def ayah_payload(ayah: dict, day_words: list[dict]) -> dict:
    words = []
    for token in ayah["words"]:
        wid = match_word_id(token, day_words)
        item = {
            "position": token["position"],
            "wordId": wid,
            "textUthmani": token["textUthmani"],
            "textImlaei": token.get("textImlaei"),
            "transliteration": token.get("transliteration"),
            "gloss": token.get("gloss") or "",
        }
        if wid:
            entry = next(w for w in day_words if w["id"] == wid)
            item["root"] = entry["root"]
            item["lemma"] = entry["lemma"]
        words.append(item)
    return {
        "verseKey": ayah["verseKey"],
        "surah": ayah["surah"],
        "ayah": ayah["ayah"],
        "textUthmani": ayah["textUthmani"],
        "textImlaei": ayah.get("textImlaei"),
        "translation": ayah["translation"],
        "audio": f"audio/ayah/{ayah['surah']}_{ayah['ayah']}.mp3",
        "words": words,
    }


def lesson_for(day: int, meta: dict, day_words: list[dict], ayah: dict) -> dict:
    ids = [w["id"] for w in day_words]
    trace = [tid for tid in meta["trace"] if tid in ids][:5]
    if len(trace) < 5:
        extras = [i for i in ids if i not in trace]
        trace = (trace + extras)[:5]
    return {
        "day": day,
        "theme": meta["theme"],
        "title": meta["title"],
        "skillIds": meta.get("skills")
        or ["vocab.recognition", "writing.core", "speaking.guided"],
        "wordIds": ids,
        "ayahs": [ayah_payload(ayah, day_words)],
        "writing": {
            "traceWordIds": trace,
            "sentencePrompt": meta["prompt"],
            "modelSentence": meta["model"],
        },
        "speaking": {
            "phrases": [
                {
                    "arabic": a,
                    "transliteration": t,
                    "translation": g,
                    "audio": f"audio/phrases/day{day}_p{i}.mp3",
                }
                for i, (a, t, g) in enumerate(meta["phrases"], start=1)
            ]
        },
        "reviewed": False,
    }


def sys_path_setup() -> None:
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))


def _apply_replacement(target: dict, lemma: str, imlaei: str, gloss: str, ref: str) -> None:
    meaning = gloss[0].upper() + gloss[1:] if gloss else imlaei
    if not meaning.endswith("."):
        meaning += "."
    target["lemma"] = lemma
    target["lemmaImlaei"] = imlaei
    target["root"] = "—"
    target["pattern"] = "—"
    target["pos"] = "word"
    target["gloss"] = gloss
    target["simpleMeaning"] = meaning
    target["note"] = (
        f"Recognize {lemma} ({gloss}) in Quranic Arabic, then use it carefully in speech and writing."
    )
    target["writingModel"] = lemma
    target["speakPrompt"] = lemma
    target["exampleSentence"] = lemma
    target["exampleSentenceGloss"] = gloss
    target["quranRefs"] = [ref] if ref else ["curriculum"]


def replace_duplicate_lemmas(all_words: list[dict]) -> None:
    """Keep first occurrence of each lemma; replace later copies with unused Quran forms."""
    from curriculum_days_rest import _ayahs40_candidates, _quran_com_candidates

    seen: set[str] = set()
    duplicates: list[dict] = []
    for word_item in all_words:
        key = bare(word_item.get("lemmaImlaei") or word_item.get("lemma") or "")
        if key and key not in seen:
            seen.add(key)
        else:
            duplicates.append(word_item)
    if not duplicates:
        return
    candidates = _quran_com_candidates()
    if len(candidates) < len(duplicates):
        candidates.extend(_ayahs40_candidates())
    unused: list[tuple[str, str, str, str]] = []
    used_new: set[str] = set()
    for lemma, imlaei, gloss, ref in candidates:
        key = bare(imlaei or lemma)
        if not key or len(key) < 2 or key in seen or key in used_new:
            continue
        used_new.add(key)
        unused.append((lemma, imlaei or lemma, gloss or imlaei, ref))
        if len(unused) >= len(duplicates):
            break
    if len(unused) < len(duplicates):
        raise SystemExit(
            f"Need {len(duplicates)} replacement lemmas, found {len(unused)}"
        )
    for word_item, (lemma, imlaei, gloss, ref) in zip(duplicates, unused):
        _apply_replacement(word_item, lemma, imlaei, gloss, ref)
        seen.add(bare(imlaei or lemma))


def main() -> None:
    ayahs = load_json(AYAH_PATH)
    day1_words = load_json(DAY1_WORDS)
    day1_lesson = load_json(DAY1_LESSON)
    sys_path_setup()
    from curriculum_days import DAYS_META

    all_words: list[dict] = []
    seen = set()
    day_words: dict[int, list[dict]] = {1: day1_words}
    for w in day1_words:
        seen.add(w["id"])
        all_words.append(w)

    for day in range(2, 41):
        rows = CATALOG.get(day)
        if not rows or len(rows) != 25:
            raise SystemExit(f"Day {day} needs 25 words, got {0 if not rows else len(rows)}")
        built = []
        for item in rows:
            if item["id"] in seen:
                raise SystemExit(f"Duplicate word id {item['id']} on day {day}")
            seen.add(item["id"])
            built.append(item)
            all_words.append(item)
        day_words[day] = built

    replace_duplicate_lemmas(all_words)

    OUT_PACK.mkdir(parents=True, exist_ok=True)
    (OUT_PACK / "words.json").write_text(
        json.dumps(all_words, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Keep day 1 lesson content, but store it in the forty pack.
    (OUT_PACK / "lesson_day1.json").write_text(
        json.dumps(day1_lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    daily_plans = [
        {
            "day": 1,
            "theme": day1_lesson["theme"],
            "skillIds": day1_lesson["skillIds"],
            "wordIds": day1_lesson["wordIds"],
            "ayahRefs": ["33:70"],
            "output": "Read 25 words; speak 3 guided phrases",
            "newWordCount": 25,
            "reviewTarget": 0,
        }
    ]

    for day in range(2, 41):
        meta = DAYS_META[day]
        ayah = ayahs[meta["ayah"]]
        lesson = lesson_for(day, meta, day_words[day], ayah)
        (OUT_PACK / f"lesson_day{day}.json").write_text(
            json.dumps(lesson, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        daily_plans.append(
            {
                "day": day,
                "theme": meta["theme"],
                "skillIds": lesson["skillIds"],
                "wordIds": lesson["wordIds"],
                "ayahRefs": [meta["ayah"]],
                "output": meta["output"],
                "newWordCount": 25,
                "reviewTarget": min(25, (day - 1) * 5),
            }
        )

    manifest = {
        "version": "2026.2.0",
        "generatedAt": "2026-12-27T00:00:00Z",
        "minAppVersion": "1.0.0",
        "defaultLocale": "en",
        "skills": load_json(ROOT / "packs" / "day1" / "manifest.json")["skills"],
        "dailyPlans": daily_plans,
        "packs": [
            {
                "id": "forty-day-foundations-v1",
                "url": "packs/forty/pack.json",
                "sha256": "bundled",
                "bytes": 0,
                "days": list(range(1, 41)),
            }
        ],
    }
    (OUT_PACK / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    ASSET_ROOT.mkdir(parents=True, exist_ok=True)
    asset_pack = ASSET_ROOT / "packs" / "forty"
    if asset_pack.exists():
        shutil.rmtree(asset_pack)
    shutil.copytree(OUT_PACK, asset_pack)
    shutil.copy2(OUT_PACK / "manifest.json", ASSET_ROOT / "manifest.json")
    # Keep day1 pack for older references.
    asset_day1 = ASSET_ROOT / "packs" / "day1"
    asset_day1.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DAY1_WORDS, asset_day1 / "words.json")
    shutil.copy2(DAY1_LESSON, asset_day1 / "lesson_day1.json")

    if any(w["id"].startswith("w_pad_") for w in all_words):
        raise SystemExit("Padded lemma ids are still present")
    unique_bares = {bare(w.get("lemmaImlaei") or w["lemma"]) for w in all_words}
    if len(unique_bares) != len(all_words):
        raise SystemExit(
            f"Expected {len(all_words)} unique lemma forms, got {len(unique_bares)}"
        )

    print(f"Wrote {len(all_words)} words and 40 lessons")
    print(f"Assets: {ASSET_ROOT}")


if __name__ == "__main__":
    main()
