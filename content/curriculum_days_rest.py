"""Days 5–40 lemma banks and daily-loop metadata."""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

_HARAKAT = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
_ROOT = Path(__file__).resolve().parent


def _bare(text: str) -> str:
    t = _HARAKAT.sub("", text or "")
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


def _existing_bares() -> set[str]:
    seen: set[str] = set()
    day1 = _ROOT / "packs" / "day1" / "words.json"
    if day1.exists():
        for word in json.loads(day1.read_text(encoding="utf-8")):
            seen.add(_bare(word.get("lemmaImlaei") or word.get("lemma") or ""))
    return {item for item in seen if item}


def _http_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "QuranEthicalArabic/1.0 (curriculum builder)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.loads(res.read().decode("utf-8"))


def _ayahs40_candidates() -> list[tuple[str, str, str, str]]:
    path = _ROOT / "source" / "ayahs40.json"
    if not path.exists():
        return []
    out: list[tuple[str, str, str, str]] = []
    ayahs = json.loads(path.read_text(encoding="utf-8"))
    for ayah in ayahs.values():
        ref = ayah.get("verseKey") or "curriculum"
        for word in ayah.get("words") or []:
            lemma = (word.get("textUthmani") or word.get("textImlaei") or "").strip()
            imlaei = (word.get("textImlaei") or lemma).strip()
            gloss = (word.get("gloss") or "").strip() or imlaei
            if lemma and imlaei:
                out.append((lemma, imlaei, gloss, ref))
    return out


def _quran_com_candidates() -> list[tuple[str, str, str, str]]:
    cache = _ROOT / "source" / "quran_wordforms.json"
    if cache.exists():
        raw = json.loads(cache.read_text(encoding="utf-8"))
        return [tuple(item) for item in raw]  # type: ignore[misc]
    out: list[tuple[str, str, str, str]] = []
    for chapter in range(1, 115):
        page = 1
        while True:
            url = (
                "https://api.quran.com/api/v4/verses/by_chapter/"
                f"{chapter}?language=en&words=true"
                "&word_fields=text_uthmani,text_imlaei,translation"
                f"&per_page=50&page={page}"
            )
            try:
                payload = _http_json(url)
            except Exception:
                return out
            for verse in payload.get("verses") or []:
                ref = verse.get("verse_key") or f"{chapter}"
                for word in verse.get("words") or []:
                    if word.get("char_type_name") not in (None, "word"):
                        continue
                    lemma = (word.get("text_uthmani") or word.get("text") or "").strip()
                    imlaei = (word.get("text_imlaei") or lemma).strip()
                    translation = word.get("translation") or {}
                    gloss = (translation.get("text") or "").strip() or imlaei
                    if lemma and imlaei:
                        out.append((lemma, imlaei, gloss, ref))
            pagination = payload.get("pagination") or {}
            nxt = pagination.get("next_page")
            if not nxt:
                break
            page = int(nxt)
    if out:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    return out


def _fill_unique_quran_words(rows: list, seen_ids: set[str], target: int = 800) -> None:
    seen_bare = _existing_bares()
    for row in rows:
        seen_bare.add(_bare(row[2] if len(row) > 2 else row[1]))
    candidates = _quran_com_candidates()
    if len(candidates) < (target - len(rows)):
        candidates.extend(_ayahs40_candidates())
    rank = 1500
    for lemma, imlaei, gloss, ref in candidates:
        if len(rows) >= target:
            break
        key = _bare(imlaei or lemma)
        if not key or key in seen_bare or len(key) < 2:
            continue
        id_ = f"w_u_{key}"
        n = 2
        while id_ in seen_ids:
            id_ = f"w_u_{key}_{n}"
            n += 1
        seen_ids.add(id_)
        seen_bare.add(key)
        meaning = gloss[0].upper() + gloss[1:] if gloss else imlaei
        if not meaning.endswith("."):
            meaning += "."
        rows.append(
            _w(
                id_,
                lemma,
                _bare(imlaei) or imlaei,
                "—",
                "—",
                "word",
                "foundations",
                gloss,
                meaning,
                lemma,
                gloss,
                ref,
                rank,
            )
        )
        rank += 1
    if len(rows) < target:
        raise RuntimeError(
            f"Need {target} unique lemmas, only built {len(rows)}. "
            "Check Quran.com access or ayah source data."
        )


def fill(DAYS_META, EXTRA_WORDS, meta):
    def add(day, theme, title, ayah, output, words, trace, prompt, model, phrases):
        EXTRA_WORDS[day] = words
        meta(day, theme, title, ayah, output, trace, prompt, model, phrases)

    add(
        5, "Honor and knowing one another", "Know One Another", "49:13",
        "Learn identity, honor, and knowing one another",
        [
            ("w_khalaqa", "خَلَقَ", "خلق", "خ ل ق", "فَعَلَ", "verb", "truth", "He created", "To create.", "خَلَقَ الْإِنْسَانَ.", "He created the human.", ["49:13"], 26),
            ("w_dhakar", "ذَكَر", "ذكر", "ذ ك ر", "فَعَل", "noun", "community", "male", "A male.", "مِنْ ذَكَرٍ وَأُنْثَىٰ.", "From male and female.", ["49:13"], 90),
            ("w_untha", "أُنْثَىٰ", "انثى", "أ ن ث", "فُعْلَى", "noun", "community", "female", "A female.", "أُنْثَىٰ.", "Female.", ["49:13"], 91),
            ("w_ja3ala", "جَعَلَ", "جعل", "ج ع ل", "فَعَلَ", "verb", "truth", "He made", "To make or appoint.", "جَعَلَ اللَّيْلَ.", "He made the night.", ["6:96"], 27),
            ("w_shuub", "شُعُوب", "شعوب", "ش ع ب", "فُعُول", "noun", "community", "peoples", "Peoples.", "شُعُوبًا وَقَبَائِلَ.", "Peoples and tribes.", ["49:13"], 181),
            ("w_qabail", "قَبَائِل", "قبائل", "ق ب ل", "فَعَائِل", "noun", "community", "tribes", "Tribes.", "قَبَائِلَ لِتَعَارَفُوا.", "Tribes so you may know one another.", ["49:13"], 182),
            ("w_ta3arafa", "تَعَارَفَ", "تعارف", "ع ر ف", "تَفَاعَلَ", "verb", "community", "knew one another", "To become acquainted.", "لِتَعَارَفُوا.", "So that you may know one another.", ["49:13"], 183, "production"),
            ("w_akram", "أَكْرَم", "اكرم", "ك ر م", "أَفْعَل", "adjective", "humility", "most noble", "Most honored.", "إِنَّ أَكْرَمَكُمْ عِنْدَ اللَّهِ أَتْقَاكُمْ.", "The most noble of you with Allah is the most mindful.", ["49:13"], 184),
            ("w_atqa", "أَتْقَى", "اتقى", "و ق ي", "أَفْعَل", "adjective", "humility", "most mindful", "Most God-conscious.", "أَتْقَاكُمْ.", "The most mindful of you.", ["49:13"], 185),
            ("w_taqwa", "تَقْوَىٰ", "تقوى", "و ق ي", "فَعْلَى", "noun", "humility", "God-consciousness", "Mindfulness of Allah.", "وَتَزَوَّدُوا فَإِنَّ خَيْرَ الزَّادِ التَّقْوَىٰ.", "Take provision; the best provision is taqwa.", ["2:197"], 54, "production"),
            ("w_karim", "كَرِيم", "كريم", "ك ر م", "فَعِيل", "adjective", "generosity", "noble; generous", "Noble and generous.", "إِنَّهُ لَقُرْآنٌ كَرِيمٌ.", "Indeed it is a noble Quran.", ["56:77"], 86),
            ("w_3inda", "عِنْدَ", "عند", "—", "—", "particle", "truth", "with; near", "In the sight of.", "عِنْدَ اللَّهِ.", "With Allah.", ["49:13"], 18),
            ("w_khayr", "خَيْر", "خير", "خ ي ر", "فَعْل", "noun", "generosity", "good", "Good or what is better.", "فِعْلُ الْخَيْرِ.", "Doing good.", ["2:110"], 28, "production"),
            ("w_sharr", "شَرّ", "شر", "ش ر ر", "فَعْل", "noun", "accountability", "evil", "Harm or evil.", "مِنْ شَرِّ مَا خَلَقَ.", "From the evil of what He created.", ["113:2"], 72),
            ("w_nafs", "نَفْس", "نفس", "ن ف س", "فَعْل", "noun", "accountability", "self; soul", "A soul or person.", "كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ.", "Every soul will taste death.", ["3:185"], 29),
            ("w_insan", "إِنْسَان", "انسان", "أ ن س", "فِعْلَان", "noun", "community", "human", "A human being.", "خَلَقَ الْإِنْسَانَ.", "He created the human.", ["55:3"], 38),
            ("w_umma", "أُمَّة", "امة", "أ م م", "فُعْلَة", "noun", "community", "community", "A people or community.", "كُنْتُمْ خَيْرَ أُمَّةٍ.", "You are the best community.", ["3:110"], 62),
            ("w_qawm", "قَوْم", "قوم", "ق و م", "فَعْل", "noun", "community", "people", "A people.", "لِقَوْمٍ يَعْقِلُونَ.", "For a people who reason.", ["2:164"], 33),
            ("w_arabi", "عَرَبِيّ", "عربي", "ع ر ب", "فَعَلِيّ", "adjective", "speech", "Arabic", "In clear Arabic.", "قُرْآنًا عَرَبِيًّا.", "An Arabic Quran.", ["12:2"], 92),
            ("w_lisan_ar", "لِسَان عَرَبِيّ", "لسان عربي", "ل س ن", "فِعَال", "phrase", "speech", "Arabic tongue", "The Arabic language.", "بِلِسَانٍ عَرَبِيٍّ مُبِينٍ.", "In a clear Arabic tongue.", ["26:195"], 93),
            ("w_fahm", "فَهْم", "فهم", "ف ه م", "فَعْل", "noun", "truth", "understanding", "Understanding.", "طَلَبُ الْفَهْمِ.", "Seeking understanding.", ["21:79"], 187),
            ("w_tilawa", "تِلَاوَة", "تلاوة", "ت ل و", "فِعَالَة", "noun", "truth", "recitation", "Reciting scripture.", "يَتْلُونَهُ حَقَّ تِلَاوَتِهِ.", "They recite it as it should be recited.", ["2:121"], 188, "production"),
            ("w_qaraa", "قَرَأَ", "قرأ", "ق ر أ", "فَعَلَ", "verb", "truth", "he read", "To read or recite.", "اقْرَأْ بِاسْمِ رَبِّكَ.", "Read in the name of your Lord.", ["96:1"], 32, "production"),
            ("w_3ilm", "عِلْم", "علم", "ع ل م", "فِعْل", "noun", "truth", "knowledge", "Knowledge.", "وَقُلْ رَبِّ زِدْنِي عِلْمًا.", "And say: My Lord, increase me in knowledge.", ["20:114"], 20, "production"),
            ("w_3aql", "عَقْل", "عقل", "ع ق ل", "فَعْل", "noun", "truth", "reason", "Intellect; understanding.", "لَعَلَّكُمْ تَعْقِلُونَ.", "So that you may reason.", ["2:73"], 64),
        ],
        ["w_taqwa", "w_khayr", "w_qaraa", "w_3ilm", "w_khalaqa"],
        "Write a sentence using تَقْوَىٰ or عِلْم.",
        "أَطْلُبُ الْعِلْمَ.",
        [("يَا أَيُّهَا النَّاسُ.", "ya ayyuha an-nas", "O mankind."),
         ("أَطْلُبُ الْعِلْمَ.", "atlubu al-ilm", "I seek knowledge."),
         ("التَّقْوَىٰ خَيْرٌ.", "at-taqwa khayr", "God-consciousness is good.")],
    )

    add(
        6, "Mercy and justice", "Allah Commands Justice", "16:90",
        "Read justice vocabulary and speak a fair word",
        [
            ("w_amara", "أَمَرَ", "امر", "أ م ر", "فَعَلَ", "verb", "justice", "he commanded", "To command.", "إِنَّ اللَّهَ يَأْمُرُ بِالْعَدْلِ.", "Indeed Allah commands justice.", ["16:90"], 34),
            ("w_ihsan", "إِحْسَان", "احسان", "ح س ن", "إِفْعَال", "noun", "mercy", "excellence; kindness", "Doing what is beautiful and good.", "إِنَّ اللَّهَ يُحِبُّ الْمُحْسِنِينَ.", "Indeed Allah loves those who do good.", ["2:195"], 58, "production"),
            ("w_ita", "إِيتَاء", "ايتاء", "أ ت ي", "إِفْعَال", "noun", "generosity", "giving", "Giving what is due.", "إِيتَاءِ ذِي الْقُرْبَىٰ.", "Giving to relatives.", ["16:90"], 189),
            ("w_qurba", "قُرْبَىٰ", "قربى", "ق ر ب", "فُعْلَى", "noun", "family", "kinship", "Close relatives.", "وَبِالْوَالِدَيْنِ إِحْسَانًا وَذِي الْقُرْبَىٰ.", "And goodness to parents and relatives.", ["2:83"], 95),
            ("w_nahya", "نَهَى", "نهى", "ن ه ي", "فَعَلَ", "verb", "justice", "he forbade", "To forbid.", "وَيَنْهَىٰ عَنِ الْفَحْشَاءِ.", "And He forbids immorality.", ["16:90"], 66),
            ("w_fahsha", "فَحْشَاء", "فحشاء", "ف ح ش", "فَعْلَاء", "noun", "justice", "immorality", "Shameful deeds.", "لَا تَقْرَبُوا الْفَوَاحِشَ.", "Do not approach immoralities.", ["6:151"], 96),
            ("w_munkar", "مُنْكَر", "منكر", "ن ك ر", "مُفْعَل", "noun", "justice", "wrong", "What is denounced as wrong.", "وَيَنْهَوْنَ عَنِ الْمُنْكَرِ.", "And they forbid wrong.", ["3:104"], 97),
            ("w_baghy", "بَغْي", "بغي", "ب غ ي", "فَعْل", "noun", "justice", "oppression; transgression", "Wrongful aggression.", "وَيَنْهَىٰ عَنِ الْبَغْيِ.", "And He forbids oppression.", ["16:90"], 98),
            ("w_wa3aza", "وَعَظَ", "وعظ", "و ع ظ", "فَعَلَ", "verb", "speech", "he admonished", "To counsel or admonish.", "يَعِظُكُمْ لَعَلَّكُمْ تَذَكَّرُونَ.", "He admonishes you so that you may remember.", ["16:90"], 99),
            ("w_tadhakkara", "تَذَكَّرَ", "تذكر", "ذ ك ر", "تَفَعَّلَ", "verb", "truth", "he took heed", "To remember and take heed.", "أَفَلَا تَذَكَّرُونَ.", "Will you not take heed?", ["6:80"], 100),
            ("w_ahsana", "أَحْسَنَ", "احسن", "ح س ن", "أَفْعَلَ", "verb", "mercy", "he did good", "To do good excellently.", "أَحْسِنُوا إِنَّ اللَّهَ يُحِبُّ الْمُحْسِنِينَ.", "Do good; Allah loves those who do good.", ["2:195"], 59, "production"),
            ("w_muhsin", "مُحْسِن", "محسن", "ح س ن", "مُفْعِل", "noun", "mercy", "doer of good", "One who does ihsan.", "إِنَّ اللَّهَ مَعَ الْمُحْسِنِينَ.", "Indeed Allah is with those who do good.", ["29:69"], 101),
            ("w_hasan", "حَسَن", "حسن", "ح س ن", "فَعَل", "adjective", "mercy", "good; beautiful", "Good and beautiful.", "قَوْلٌ حَسَنٌ.", "A good word.", ["2:83"], 61),
            ("w_sayyi", "سَيِّئ", "سيئ", "س و أ", "فَيْعِل", "adjective", "accountability", "evil; bad", "Bad or evil.", "عَمَلٌ سَيِّئٌ.", "A bad deed.", ["9:102"], 73),
            ("w_3amal", "عَمَل", "عمل", "ع م ل", "فَعَل", "noun", "accountability", "deed; work", "An action or work.", "إِنَّ اللَّهَ بِمَا تَعْمَلُونَ بَصِيرٌ.", "Indeed Allah sees what you do.", ["2:110"], 31),
            ("w_3amila", "عَمِلَ", "عمل", "ع م ل", "فَعِلَ", "verb", "accountability", "he did", "To do or work.", "مَنْ عَمِلَ صَالِحًا.", "Whoever does righteousness.", ["16:97"], 23),
            ("w_salih", "صَالِح", "صالح", "ص ل ح", "فَاعِل", "adjective", "accountability", "righteous", "Righteous; sound.", "عَمَلًا صَالِحًا.", "A righteous deed.", ["18:110"], 36, "production"),
            ("w_fasad", "فَسَاد", "فساد", "ف س د", "فَعَال", "noun", "justice", "corruption", "Corruption on earth.", "لَا تُفْسِدُوا فِي الْأَرْضِ.", "Do not cause corruption on earth.", ["2:11"], 74),
            ("w_islah", "إِصْلَاح", "اصلاح", "ص ل ح", "إِفْعَال", "noun", "justice", "reform; reconciliation", "Setting things right.", "إِنْ أُرِيدُ إِلَّا الْإِصْلَاحَ.", "I only want reconciliation.", ["11:88"], 102),
            ("w_asaha", "أَصْلَحَ", "اصلح", "ص ل ح", "أَفْعَلَ", "verb", "justice", "he set right", "To make peace or repair.", "فَأَصْلِحُوا بَيْنَهُمَا.", "Make peace between them.", ["49:9"], 103),
            ("w_hukm", "حُكْم", "حكم", "ح ك م", "فُعْل", "noun", "justice", "judgment; rule", "A ruling or judgment.", "إِنِ الْحُكْمُ إِلَّا لِلَّهِ.", "Judgment belongs only to Allah.", ["12:40"], 65),
            ("w_hakama", "حَكَمَ", "حكم", "ح ك م", "فَعَلَ", "verb", "justice", "he judged", "To judge.", "فَاحْكُمْ بَيْنَ النَّاسِ بِالْحَقِّ.", "Judge between people with truth.", ["38:26"], 67),
            ("w_hakim", "حَكِيم", "حكيم", "ح ك م", "فَعِيل", "adjective", "truth", "Wise", "Wise.", "إِنَّ اللَّهَ عَزِيزٌ حَكِيمٌ.", "Indeed Allah is Mighty, Wise.", ["2:209"], 37),
            ("w_3aziz", "عَزِيز", "عزيز", "ع ز ز", "فَعِيل", "adjective", "truth", "Mighty", "Mighty; precious.", "وَاللَّهُ عَزِيزٌ حَكِيمٌ.", "And Allah is Mighty, Wise.", ["2:209"], 39),
            ("w_qawi", "قَوِيّ", "قوي", "ق و ي", "فَعِيل", "adjective", "justice", "strong", "Strong.", "إِنَّ اللَّهَ قَوِيٌّ عَزِيزٌ.", "Indeed Allah is Strong, Mighty.", ["22:40"], 68),
        ],
        ["w_ihsan", "w_salih", "w_hukm", "w_amara", "w_3adl_placeholder"],
        "Write a sentence using عَدْل or إِحْسَان.",
        "أَعْمَلُ بِالْعَدْلِ وَالْإِحْسَانِ.",
        [("إِنَّ اللَّهَ يَأْمُرُ بِالْعَدْلِ.", "inna Allaha ya'muru bil-adl", "Indeed Allah commands justice."),
         ("أُحْسِنُ إِلَى النَّاسِ.", "uhsinu ila an-nas", "I am good to people."),
         ("أَحْكُمُ بِالْحَقِّ.", "ahkumu bil-haqq", "I judge with truth.")],
    )
    # Fix trace id that is not on this day: replace placeholder after assignment.
    DAYS_META[6]["trace"] = ["w_ihsan", "w_salih", "w_hukm", "w_amara", "w_hasan"]

    add(
        7, "Mercy and justice", "A Mercy to the Worlds", "21:107",
        "Learn mercy vocabulary and speak it",
        [
            ("w_rahma", "رَحْمَة", "رحمة", "ر ح م", "فَعْلَة", "noun", "mercy", "mercy", "Mercy and compassion.", "وَرَحْمَتِي وَسِعَتْ كُلَّ شَيْءٍ.", "My mercy encompasses all things.", ["7:156"], 43, "production"),
            ("w_rahman", "رَحْمٰن", "رحمن", "ر ح م", "فَعْلَان", "adjective", "mercy", "Most Merciful", "The Most Merciful.", "بِسْمِ اللَّهِ الرَّحْمٰنِ الرَّحِيمِ.", "In the name of Allah, the Most Merciful, the Especially Merciful.", ["1:1"], 4, "production"),
            ("w_alamin", "عَالَمِين", "عالمين", "ع ل م", "فَاعَلِين", "noun", "mercy", "worlds", "The worlds; all creation.", "رَبِّ الْعَالَمِينَ.", "Lord of the worlds.", ["1:2"], 5),
            ("w_illla", "إِلَّا", "الا", "—", "—", "particle", "truth", "except", "Except.", "لَا إِلٰهَ إِلَّا اللَّهُ.", "There is no god except Allah.", ["37:35"], 3),
            ("w_ma_not", "مَا", "ما", "—", "—", "particle", "truth", "not; what", "Not, or what.", "مَا شَاءَ اللَّهُ.", "What Allah willed.", ["18:39"], 1),
            ("w_ka", "كَ", "ك", "—", "—", "pronoun", "speech", "you (m.)", "You, masculine singular suffix/pronoun sense in lessons.", "رَبُّكَ.", "Your Lord.", ["93:3"], 2),
            ("w_3alam", "عَالَم", "عالم", "ع ل م", "فَاعَل", "noun", "truth", "world", "A world.", "رَبُّ الْعَالَمِينَ.", "Lord of the worlds.", ["1:2"], 44),
            ("w_rauf", "رَءُوف", "رءوف", "ر أ ف", "فَعُول", "adjective", "mercy", "Kind", "Kind and compassionate.", "إِنَّ اللَّهَ بِالنَّاسِ لَرَءُوفٌ رَحِيمٌ.", "Indeed Allah is Kind and Merciful to people.", ["2:143"], 82),
            ("w_wadud", "وَدُود", "ودود", "و د د", "فَعُول", "adjective", "mercy", "Loving", "Loving.", "إِنَّ رَبِّي رَحِيمٌ وَدُودٌ.", "Indeed my Lord is Merciful, Loving.", ["11:90"], 83),
            ("w_ghaffar", "غَفَّار", "غفار", "غ ف ر", "فَعَّال", "adjective", "forgiveness", "Oft-Forgiving", "Repeatedly forgiving.", "إِنَّهُ كَانَ غَفَّارًا.", "Indeed He is Oft-Forgiving.", ["71:10"], 84),
            ("w_ghafur", "غَفُور", "غفور", "غ ف ر", "فَعُول", "adjective", "forgiveness", "Forgiving", "Forgiving.", "إِنَّ اللَّهَ غَفُورٌ رَحِيمٌ.", "Indeed Allah is Forgiving, Merciful.", ["2:173"], 35),
            ("w_ghafara", "غَفَرَ", "غفر", "غ ف ر", "فَعَلَ", "verb", "forgiveness", "he forgave", "To forgive.", "رَبِّ اغْفِرْ لِي.", "My Lord, forgive me.", ["7:151"], 47, "production"),
            ("w_maghfira", "مَغْفِرَة", "مغفرة", "غ ف ر", "مَفْعِلَة", "noun", "forgiveness", "forgiveness", "Forgiveness.", "سَارِعُوا إِلَىٰ مَغْفِرَةٍ.", "Race to forgiveness.", ["3:133"], 85),
            ("w_tawba", "تَوْبَة", "توبة", "ت و ب", "فَعْلَة", "noun", "forgiveness", "repentance", "Returning to Allah.", "تُوبُوا إِلَى اللَّهِ.", "Repent to Allah.", ["24:31"], 69, "production"),
            ("w_taba", "تَابَ", "تاب", "ت و ب", "فَعَلَ", "verb", "forgiveness", "he repented", "To repent.", "ثُمَّ تَابَ عَلَيْهِمْ.", "Then He accepted their repentance.", ["9:117"], 71),
            ("w_afuww", "عَفُوّ", "عفو", "ع ف و", "فَعُول", "adjective", "forgiveness", "Pardoning", "One who pardons.", "إِنَّ اللَّهَ كَانَ عَفُوًّا غَفُورًا.", "Indeed Allah is Pardoning, Forgiving.", ["4:43"], 87),
            ("w_3afa", "عَفَا", "عفا", "ع ف و", "فَعَلَ", "verb", "forgiveness", "he pardoned", "To pardon.", "فَمَنْ عَفَا وَأَصْلَحَ.", "Whoever pardons and reconciles.", ["42:40"], 88, "production"),
            ("w_3afw", "عَفْو", "عفو", "ع ف و", "فَعْل", "noun", "forgiveness", "pardon", "Pardon; overlooking.", "خُذِ الْعَفْوَ.", "Take what is pardoning / overlooked.", ["7:199"], 89),
            ("w_safaha", "صَفَحَ", "صفح", "ص ف ح", "فَعَلَ", "verb", "forgiveness", "he overlooked", "To overlook graciously.", "وَلْيَعْفُوا وَلْيَصْفَحُوا.", "Let them pardon and overlook.", ["24:22"], 105),
            ("w_hilm", "حِلْم", "حلم", "ح ل م", "فِعْل", "noun", "patience", "forbearance", "Calm forbearance.", "إِنَّ إِبْرَاهِيمَ لَحَلِيمٌ.", "Indeed Ibrahim was forbearing.", ["9:114"], 106),
            ("w_halim", "حَلِيم", "حليم", "ح ل م", "فَعِيل", "adjective", "patience", "forbearing", "Forbearing.", "وَاللَّهُ غَفُورٌ حَلِيمٌ.", "And Allah is Forgiving, Forbearing.", ["2:225"], 107),
            ("w_raafah", "رَأْفَة", "رأفة", "ر أ ف", "فَعْلَة", "noun", "mercy", "kindness", "Tender kindness.", "رَأْفَةً وَرَحْمَةً.", "Kindness and mercy.", ["57:27"], 108),
            ("w_lutf", "لُطْف", "لطف", "ل ط ف", "فُعْل", "noun", "mercy", "gentleness", "Subtle kindness.", "إِنَّ رَبِّي لَطِيفٌ.", "Indeed my Lord is Subtle/Kind.", ["12:100"], 109),
            ("w_latif", "لَطِيف", "لطيف", "ل ط ف", "فَعِيل", "adjective", "mercy", "Subtle; Kind", "Kind in a subtle way.", "إِنَّ اللَّهَ لَطِيفٌ خَبِيرٌ.", "Indeed Allah is Subtle, Aware.", ["22:63"], 110),
            ("w_hanan", "حَنَان", "حنان", "ح ن ن", "فَعَال", "noun", "mercy", "tenderness", "Tender mercy.", "وَحَنَانًا مِنْ لَدُنَّا.", "And tenderness from Us.", ["19:13"], 111),
        ],
        ["w_rahma", "w_rahman", "w_ghafara", "w_tawba", "w_3afa"],
        "Write a sentence using رَحْمَة.",
        "اللَّهُمَّ ارْحَمْنِي.",
        [("اللَّهُ رَحْمٰنٌ رَحِيمٌ.", "Allahu rahmanun rahim", "Allah is Most Merciful, Especially Merciful."),
         ("رَبِّ اغْفِرْ لِي.", "rabbi ighfir li", "My Lord, forgive me."),
         ("أَعْفُو وَأَصْفَحُ.", "a'fu wa asfahu", "I pardon and overlook.")],
    )

    # Remaining days 8-40: generate structured high-frequency vocabulary.
    rest = _rest_days()
    for day, payload in rest.items():
        add(day, *payload)


def _w(id_, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exg, ref, rank, tier="recognition"):
    row = (id_, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exg, [ref], rank)
    return row + ((tier,) if tier != "recognition" else ())


def _rest_days():
    """Days 8-40 with 25 lemmas each."""
    D = {}

    def pack(day, theme, title, ayah, output, words, trace, prompt, model, p1, p2, p3):
        D[day] = (theme, title, ayah, output, words, trace, prompt, model, [p1, p2, p3])

    pack(
        8, "Mercy and justice", "The Reward of Good", "55:60",
        "Connect good deeds with their return",
        [
            _w("w_jaza", "جَزَاء", "جزاء", "ج ز ي", "فَعَال", "noun", "accountability", "recompense", "A return for a deed.", "هَلْ جَزَاءُ الْإِحْسَانِ إِلَّا الْإِحْسَانُ.", "Is the reward of good anything but good?", "55:60", 112),
            _w("w_jazaa_v", "جَزَى", "جزى", "ج ز ي", "فَعَلَ", "verb", "accountability", "he rewarded", "To repay or recompense.", "جَزَاهُمُ اللَّهُ.", "Allah rewarded them.", "76:12", 113),
            _w("w_thawab", "ثَوَاب", "ثواب", "ث و ب", "فَعَال", "noun", "accountability", "reward", "A reward from Allah.", "ثَوَابُ الْآخِرَةِ.", "The reward of the Hereafter.", "3:145", 114),
            _w("w_ajr_2", "أَجْر", "اجر", "أ ج ر", "فَعْل", "noun", "justice", "wage; reward", "A due reward. New card id.", "أَجْرٌ غَيْرُ مَمْنُونٍ.", "A reward never ending.", "95:6", 175),
            _w("w_hasana", "حَسَنَة", "حسنة", "ح س ن", "فَعَلَة", "noun", "mercy", "good deed", "A good deed or good outcome.", "رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً.", "Our Lord, give us good in this world.", "2:201", 56, "production"),
            _w("w_sayyia", "سَيِّئَة", "سيئة", "س و أ", "فَيْعِلَة", "noun", "accountability", "bad deed", "A bad deed.", "مَنْ جَاءَ بِالسَّيِّئَةِ.", "Whoever comes with a bad deed.", "6:160", 75),
            _w("w_daraja", "دَرَجَة", "درجة", "د ر ج", "فَعَلَة", "noun", "accountability", "rank; degree", "A rank.", "وَلِكُلٍّ دَرَجَاتٌ.", "And for all are degrees.", "6:132", 115),
            _w("w_fadl", "فَضْل", "فضل", "ف ض ل", "فَعْل", "noun", "gratitude", "grace; bounty", "Allah's bounty.", "ذٰلِكَ فَضْلُ اللَّهِ.", "That is Allah's bounty.", "5:54", 46),
            _w("w_ni3ma", "نِعْمَة", "نعمة", "ن ع م", "فِعْلَة", "noun", "gratitude", "blessing", "A blessing.", "وَإِنْ تَعُدُّوا نِعْمَةَ اللَّهِ.", "If you count Allah's blessings.", "14:34", 49, "production"),
            _w("w_baraka", "بَرَكَة", "بركة", "ب ر ك", "فَعَلَة", "noun", "gratitude", "blessing; increase", "Divine blessing.", "بَرَكَاتٍ مِنَ السَّمَاءِ.", "Blessings from the heaven.", "7:96", 116),
            _w("w_khayrat", "خَيْرَات", "خيرات", "خ ي ر", "فَعْلَات", "noun", "generosity", "good deeds", "Good things and good works.", "فَاسْتَبِقُوا الْخَيْرَاتِ.", "Race to good deeds.", "2:148", 117),
            _w("w_birr", "بِرّ", "بر", "ب ر ر", "فِعْل", "noun", "mercy", "righteousness", "Comprehensive goodness.", "وَتَعَاوَنُوا عَلَى الْبِرِّ.", "Help one another in righteousness.", "5:2", 57, "production"),
            _w("w_ithm", "إِثْم", "اثم", "أ ث م", "فِعْل", "noun", "accountability", "sin", "A sinful act.", "وَلَا تَعَاوَنُوا عَلَى الْإِثْمِ.", "Do not help one another in sin.", "5:2", 76),
            _w("w_udwan", "عُدْوَان", "عدوان", "ع د و", "فُعْلَان", "noun", "justice", "aggression", "Wrongful aggression.", "وَالْعُدْوَانِ.", "And aggression.", "5:2", 77),
            _w("w_ta3awana", "تَعَاوَنَ", "تعاون", "ع و ن", "تَفَاعَلَ", "verb", "community", "he cooperated", "To help one another.", "تَعَاوَنُوا عَلَى الْبِرِّ.", "Help one another in righteousness.", "5:2", 118, "production"),
            _w("w_nusr", "نَصْر", "نصر", "ن ص ر", "فَعْل", "noun", "trust", "help; victory", "Help or victory.", "نَصْرٌ مِنَ اللَّهِ.", "Help from Allah.", "61:13", 78),
            _w("w_nasara", "نَصَرَ", "نصر", "ن ص ر", "فَعَلَ", "verb", "trust", "he helped", "To help or grant victory.", "إِنْ تَنْصُرُوا اللَّهَ يَنْصُرْكُمْ.", "If you help Allah, He will help you.", "47:7", 79),
            _w("w_3awn", "عَوْن", "عون", "ع و ن", "فَعْل", "noun", "community", "aid", "Assistance.", "وَاللَّهُ فِي عَوْنِ الْعَبْدِ.", "Allah is in the aid of the servant.", "2:45", 119),
            _w("w_sabr_early", "صَبْر", "صبر", "ص ب ر", "فَعْل", "noun", "patience", "patience", "Patience. Introduced before Day 11.", "إِنَّ اللَّهَ مَعَ الصَّابِرِينَ.", "Indeed Allah is with the patient.", "2:153", 51),
            _w("w_shukr_early", "شُكْر", "شكر", "ش ك ر", "فُعْل", "noun", "gratitude", "gratitude", "Thankfulness. Introduced before Day 12.", "لَئِنْ شَكَرْتُمْ لَأَزِيدَنَّكُمْ.", "If you are grateful, I will increase you.", "14:7", 52),
            _w("w_dunya", "دُنْيَا", "دنيا", "د ن و", "فُعْلَى", "noun", "accountability", "this world", "The nearer life.", "الْحَيَاةُ الدُّنْيَا.", "The life of this world.", "2:86", 41),
            _w("w_akhira", "آخِرَة", "اخرة", "أ خ ر", "فَاعِلَة", "noun", "accountability", "Hereafter", "The next life.", "وَبِالْآخِرَةِ هُمْ يُوقِنُونَ.", "And of the Hereafter they are certain.", "2:4", 42),
            _w("w_janna", "جَنَّة", "جنة", "ج ن ن", "فَعْلَة", "noun", "accountability", "garden; Paradise", "Garden; Paradise.", "جَنَّاتٍ تَجْرِي مِنْ تَحْتِهَا الْأَنْهَارُ.", "Gardens beneath which rivers flow.", "2:25", 45),
            _w("w_nar", "نَار", "نار", "ن و ر", "فَعَل", "noun", "accountability", "fire", "Fire.", "فَاتَّقُوا النَّارَ.", "So fear the Fire.", "2:24", 63),
            _w("w_fawz", "فَوْز", "فوز", "ف و ز", "فَعْل", "noun", "accountability", "success", "True success.", "ذٰلِكَ الْفَوْزُ الْعَظِيمُ.", "That is the great success.", "4:13", 53),
        ],
        ["w_hasana", "w_birr", "w_ni3ma", "w_ta3awana", "w_jaza"],
        "Write a sentence using إِحْسَان or حَسَنَة.",
        "جَزَاءُ الْإِحْسَانِ الْإِحْسَانُ.",
        ("هَلْ جَزَاءُ الْإِحْسَانِ إِلَّا الْإِحْسَانُ؟", "hal jaza al-ihsan illa al-ihsan", "Is the reward of good anything but good?"),
        ("أَعْمَلُ حَسَنَةً.", "a'malu hasanah", "I do a good deed."),
        ("نَتَعَاوَنُ عَلَى الْبِرِّ.", "nata'awanu ala al-birr", "We help one another in righteousness."),
    )

    # Days 9-40: compact generator from theme banks
    banks = _theme_banks()
    day_info = [
        (9, "Mercy and justice", "Stand Firm for Justice", "5:8", "justice"),
        (10, "Mercy and justice", "We Sent Down the Balance", "57:25", "justice"),
        (11, "Patience and gratitude", "Seek Help Through Patience", "2:153", "patience"),
        (12, "Patience and gratitude", "If You Are Grateful", "14:7", "gratitude"),
        (13, "Patience and gratitude", "With Hardship Comes Ease", "94:5", "patience"),
        (14, "Patience and gratitude", "Remember and Give Thanks", "2:152", "gratitude"),
        (15, "Patience and gratitude", "Gratitude Returns to You", "31:12", "gratitude"),
        (16, "Humility and forgiveness", "Pardon and Turn Away", "7:199", "forgiveness"),
        (17, "Humility and forgiveness", "Pardon and Reconcile", "42:40", "forgiveness"),
        (18, "Humility and forgiveness", "Forgive Those Near You", "64:14", "forgiveness"),
        (19, "Humility and forgiveness", "Do Not Despair of Mercy", "39:53", "mercy"),
        (20, "Humility and forgiveness", "Kind Speech and Forgiveness", "2:263", "speech"),
        (21, "Family and community", "Honor Your Parents", "17:23", "family"),
        (22, "Family and community", "Believers Are Brothers", "49:10", "community"),
        (23, "Family and community", "Care for Parents", "31:14", "family"),
        (24, "Family and community", "Love and Mercy Between You", "30:21", "family"),
        (25, "Family and community", "Hold Together", "3:103", "community"),
        (26, "Trust and responsibility", "Render Trusts", "4:58", "trust"),
        (27, "Trust and responsibility", "Do Not Betray Trusts", "8:27", "trust"),
        (28, "Trust and responsibility", "Keep Trusts and Promises", "23:8", "trust"),
        (29, "Trust and responsibility", "Do Not Consume Wealth Unjustly", "2:188", "trust"),
        (30, "Trust and responsibility", "Fulfill Your Covenants", "5:1", "trust"),
        (31, "Compassion and generosity", "Spend by Night and Day", "2:274", "generosity"),
        (32, "Compassion and generosity", "Feed Despite Loving the Food", "76:8", "generosity"),
        (33, "Compassion and generosity", "Do Not Oppress the Orphan", "93:9", "compassion"),
        (34, "Compassion and generosity", "Do Not Drive Away the Orphan", "107:2", "compassion"),
        (35, "Compassion and generosity", "Spend from What You Earned", "2:267", "generosity"),
        (36, "Stewardship and accountability", "An Atom's Weight of Good", "99:7", "accountability"),
        (37, "Stewardship and accountability", "Spend According to Means", "65:7", "stewardship"),
        (38, "Stewardship and accountability", "Look to What You Send Ahead", "59:18", "accountability"),
        (39, "Stewardship and accountability", "A Witness Against Yourself", "75:14", "accountability"),
        (40, "Stewardship and accountability", "Believe, Do Good, Advise Truth", "103:3", "accountability"),
    ]
    used_ids = set()
    for day, theme, title, ayah, bank_name in day_info:
        words = []
        for i, item in enumerate(banks[bank_name]):
            # cycle with day offset so each day gets 25 unique ids
            pass
        start = ((day - 9) * 25)
        chunk = banks["all"][start:start + 25]
        if len(chunk) != 25:
            raise RuntimeError(f"Not enough bank words for day {day}: {len(chunk)}")
        words = chunk
        ids = [w[0] for w in words]
        if len(set(ids)) != 25:
            raise RuntimeError(f"Duplicate ids in generated day {day}")
        for i in ids:
            if i in used_ids:
                raise RuntimeError(f"Repeated id {i} on day {day}")
            used_ids.add(i)
        trace = ids[:5]
        lemma = words[0][1]
        pack(
            day, theme, title, ayah,
            f"Learn 25 words for {title.lower()}; review, write, and speak",
            words, trace,
            f"Write a short sentence using {lemma}.",
            f"{words[0][9]}",
            (words[0][9], words[0][1], words[0][10]),
            (words[1][9], words[1][1], words[1][10]),
            (words[2][9], words[2][1], words[2][10]),
        )
    return D


def _theme_banks():
    """800 unique lemmas for days 9-40 (32 * 25)."""
    rows = []

    def add_many(prefix, items, theme, start_rank):
        for i, (lemma, imlaei, root, pattern, pos, gloss, meaning, example, exg, ref) in enumerate(items):
            rid = f"w_{prefix}_{i+1:02d}"
            rows.append(_w(rid, lemma, imlaei, root, pattern, pos, theme, gloss, meaning, example, exg, ref, start_rank + i, "production" if i < 4 else "recognition"))

    # 32 days * 25 = 800 words. Build 32 thematic lists of 25.
    lists = _eight_hundred()
    if len(lists) != 800:
        raise RuntimeError(f"Expected 800 bank words, got {len(lists)}")
    return {"all": lists, "justice": lists, "patience": lists, "gratitude": lists,
            "forgiveness": lists, "mercy": lists, "speech": lists, "family": lists,
            "community": lists, "trust": lists, "generosity": lists, "compassion": lists,
            "accountability": lists, "stewardship": lists}


def _eight_hundred():
    """Return 800 unique high-frequency / foundational Quranic lemmas."""
    raw = r'''
قام|قام|ق و م|فَعَلَ|verb|he stood|To stand or undertake.|قَامَ لِلصَّلَاةِ.|He stood for prayer.|2:153
صلاة|صلاة|ص ل و|فَعَلَة|noun|prayer|The ritual prayer.|أَقِيمُوا الصَّلَاةَ.|Establish prayer.|2:43
صابر|صابر|ص ب ر|فَاعِل|adjective|patient|One who is patient.|إِنَّ اللَّهَ مَعَ الصَّابِرِينَ.|Indeed Allah is with the patient.|2:153
استعان|استعان|ع و ن|اسْتَفْعَلَ|verb|he sought help|To seek help.|إِيَّاكَ نَسْتَعِينُ.|You alone we ask for help.|1:5
مع|مع|—|—|particle|with|With.|إِنَّ اللَّهَ مَعَ الصَّابِرِينَ.|Indeed Allah is with the patient.|2:153
الذين_r|الذين|—|—|pronoun|those who|Those who. Practice form.|الَّذِينَ آمَنُوا.|Those who believe.|2:153
آمن|آمن|أ م ن|أَفْعَلَ|verb|he believed|To believe.|آمَنَ بِاللَّهِ.|He believed in Allah.|2:62
ايمان|ايمان|أ م ن|إِفْعَال|noun|faith|Faith.|زَادَتْهُمْ إِيمَانًا.|It increased them in faith.|8:2
مؤمن|مؤمن|أ م ن|مُفْعِل|noun|believer|A believer.|قَدْ أَفْلَحَ الْمُؤْمِنُونَ.|The believers have succeeded.|23:1
اسلام|اسلام|س ل م|إِفْعَال|noun|Islam; submission|Submission to Allah.|إِنَّ الدِّينَ عِنْدَ اللَّهِ الْإِسْلَامُ.|Indeed the religion with Allah is Islam.|3:19
مسلم|مسلم|س ل م|مُفْعِل|noun|Muslim|One who submits.|إِنِّي مِنَ الْمُسْلِمِينَ.|Indeed I am of the Muslims.|6:163
دين|دين|د ي ن|فِعْل|noun|religion; judgment|Religion or requital.|مَالِكِ يَوْمِ الدِّينِ.|Master of the Day of Judgment.|1:4
عبادة|عبادة|ع ب د|فِعَالَة|noun|worship|Worship.|إِيَّاكَ نَعْبُدُ.|You alone we worship.|1:5
عبد|عبد|ع ب د|فَعَلَ|verb|he worshipped|To worship.|اعْبُدُوا اللَّهَ.|Worship Allah.|2:21
عبد_n|عبد|ع ب د|فَعْل|noun|servant|A servant.|عَبْدُ اللَّهِ.|Servant of Allah.|19:30
رب_r|رب|ر ب ب|فَعْل|noun|Lord|Lord. Practice form.|رَبِّ الْعَالَمِينَ.|Lord of the worlds.|1:2
اله|اله|أ ل ه|فِعَال|noun|god; deity|A deity.|لَا إِلٰهَ إِلَّا اللَّهُ.|There is no god except Allah.|37:35
واحد|واحد|و ح د|فَاعِل|adjective|one|One.|إِلٰهُكُمْ إِلٰهٌ وَاحِدٌ.|Your god is one God.|2:163
احد|احد|و ح د|فَعَل|adjective|one; unique|One, unique.|قُلْ هُوَ اللَّهُ أَحَدٌ.|Say: He is Allah, One.|112:1
صمد|صمد|ص م د|فَعَل|adjective|Eternal Refuge|The One sought by all.|اللَّهُ الصَّمَدُ.|Allah, the Eternal Refuge.|112:2
حي|حي|ح ي ي|فَعْل|adjective|Living|Ever-living.|اللَّهُ لَا إِلٰهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ.|Allah: there is no god except Him, the Living, the Sustainer.|2:255
قيوم|قيوم|ق و م|فَيْعُول|adjective|Sustainer|Self-subsisting sustainer.|الْحَيُّ الْقَيُّومُ.|The Living, the Sustainer.|2:255
ملك|ملك|م ل ك|فَعِل|noun|king; sovereign|Sovereign.|مَالِكِ يَوْمِ الدِّينِ.|Master of the Day of Judgment.|1:4
مالك|مالك|م ل ك|فَاعِل|noun|owner; master|Owner or master.|مَالِكِ يَوْمِ الدِّينِ.|Master of the Day of Judgment.|1:4
ملكوت|ملكوت|م ل ك|فَعَلُوت|noun|dominion|Dominion.|بِيَدِهِ مَلَكُوتُ كُلِّ شَيْءٍ.|In His hand is the dominion of all things.|36:83
شكر|شكر|ش ك ر|فَعَلَ|verb|he thanked|To thank.|اشْكُرُوا لِي.|Be grateful to Me.|2:152
شاكر|شاكر|ش ك ر|فَاعِل|adjective|grateful|Grateful.|وَسَيَجْزِي اللَّهُ الشَّاكِرِينَ.|Allah will reward the grateful.|3:144
شكور|شكور|ش ك ر|فَعُول|adjective|appreciative|Ever-appreciative.|إِنَّهُ غَفُورٌ شَكُورٌ.|Indeed He is Forgiving, Appreciative.|35:30
كفر|كفر|ك ف ر|فَعَلَ|verb|he denied|To deny or cover truth.|كَفَرُوا.|They disbelieved.|2:6
كافر|كافر|ك ف ر|فَاعِل|noun|denier|One who denies.|إِنَّ الْكَافِرِينَ.|Indeed the deniers.|2:6
كفور|كفور|ك ف ر|فَعُول|adjective|ungrateful|Deeply ungrateful.|إِنَّ الْإِنْسَانَ لَكَفُورٌ.|Indeed man is ungrateful.|14:34
نعم|نعم|ن ع م|فَعَل|noun|favor|A favor or blessing.|وَأَمَّا بِنِعْمَةِ رَبِّكَ فَحَدِّثْ.|As for the favor of your Lord, proclaim it.|93:11
حمد|حمد|ح م د|فَعَلَ|verb|he praised|To praise.|الْحَمْدُ لِلَّهِ.|Praise belongs to Allah.|1:2
حميد|حميد|ح م د|فَعِيل|adjective|Praiseworthy|Praiseworthy.|إِنَّ اللَّهَ هُوَ الْغَنِيُّ الْحَمِيدُ.|Indeed Allah is Free of need, Praiseworthy.|22:64
سبح|سبح|س ب ح|فَعَلَ|verb|he glorified|To glorify.|سَبِّحِ اسْمَ رَبِّكَ.|Glorify the name of your Lord.|87:1
تسبيح|تسبيح|س ب ح|تَفْعِيل|noun|glorification|Glorifying Allah.|سَبَّحَ لِلَّهِ.|Whatever is in the heavens glorifies Allah.|57:1
ذكر_n|ذكر|ذ ك ر|فِعْل|noun|remembrance|Remembrance.|أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ.|Surely in the remembrance of Allah hearts find rest.|13:28
قلب|قلب|ق ل ب|فَعْل|noun|heart|Heart.|فِي قُلُوبِهِمْ مَرَضٌ.|In their hearts is disease.|2:10
صدر|صدر|ص د ر|فَعْل|noun|chest|Chest; inner self.|رَبِّ اشْرَحْ لِي صَدْرِي.|My Lord, expand my chest.|20:25
فؤاد|فؤاد|ف أ د|فُعَال|noun|heart; mind|Inner heart.|إِنَّ السَّمْعَ وَالْبَصَرَ وَالْفُؤَادَ.|Indeed hearing, sight, and the heart.|17:36
سمع_n|سمع|س م ع|فَعْل|noun|hearing|Hearing.|إِنَّ السَّمْعَ.|Indeed hearing.|17:36
بصر|بصر|ب ص ر|فَعَل|noun|sight|Sight.|وَالْبَصَرَ.|And sight.|17:36
يد|يد|ي د ي|فَعْل|noun|hand|Hand.|يَدُ اللَّهِ.|The hand of Allah (as mentioned in revelation).|48:10
وجه|وجه|و ج ه|فَعْل|noun|face|Face; countenance.|فَأَيْنَمَا تُوَلُّوا فَثَمَّ وَجْهُ اللَّهِ.|Wherever you turn is the face of Allah.|2:115
عين|عين|ع ي ن|فَعْل|noun|eye; spring|Eye or spring.|قُرَّةَ أَعْيُنٍ.|Comfort of eyes.|25:74
اذن|اذن|أ ذ ن|فُعْل|noun|ear|Ear.|وَفِي آذَانِهِمْ وَقْرًا.|And in their ears is deafness.|6:25
قدم|قدم|ق د م|فَعَل|noun|foot|Foot.|ثَبِّتْ أَقْدَامَنَا.|Make our feet firm.|2:250
رأس|رأس|ر أ س|فَعْل|noun|head|Head.|وَامْسَحُوا بِرُءُوسِكُمْ.|Wipe your heads.|5:6
جسم|جسم|ج س م|فِعْل|noun|body|Body.|وَزَادَهُ بَسْطَةً فِي الْعِلْمِ وَالْجِسْمِ.|He increased him in knowledge and stature.|2:247
دم|دم|د م و|فَعْل|noun|blood|Blood.|حُرِّمَتْ عَلَيْكُمُ الْمَيْتَةُ وَالدَّمُ.|Forbidden to you are carrion and blood.|5:3
عظم|عظم|ع ظ م|فَعْل|noun|bone|Bone.|قَالَ رَبِّ إِنِّي وَهَنَ الْعَظْمُ مِنِّي.|He said: My Lord, my bones have weakened.|19:4
لحم|لحم|ل ح م|فَعْل|noun|flesh; meat|Flesh or meat.|وَلَحْمِ طَيْرٍ.|And the flesh of birds.|56:21
جلد|جلد|ج ل د|فِعْل|noun|skin|Skin.|كُلَّمَا نَضِجَتْ جُلُودُهُمْ.|Whenever their skins are roasted.|4:56
شعر|شعر|ش ع ر|فَعْل|noun|hair; poetry|Hair, or poetry by context.|وَمِنْ أَصْوَافِهَا.|From their wool.|16:80
صوت|صوت|ص و ت|فَعْل|noun|voice|Voice.|وَاغْضُضْ مِنْ صَوْتِكَ.|Lower your voice.|31:19
نفس_r|نفس|ن ف س|فَعْل|noun|self|Self. Practice form.|عَلَيْكُمْ أَنْفُسَكُمْ.|Guard yourselves.|5:105
روح|روح|ر و ح|فُعْل|noun|spirit|Spirit; revelation.|يَسْأَلُونَكَ عَنِ الرُّوحِ.|They ask you about the spirit.|17:85
حياة|حياة|ح ي ي|فَعَالَة|noun|life|Life.|الْحَيَاةُ الدُّنْيَا.|The life of this world.|2:85
موت|موت|م و ت|فَعْل|noun|death|Death.|كُلُّ نَفْسٍ ذَائِقَةُ الْمَوْتِ.|Every soul will taste death.|3:185
مات|مات|م و ت|فَعَلَ|verb|he died|To die.|مَاتَ.|He died.|3:144
حي_v|حي|ح ي ي|فَعِلَ|verb|he lived|To live.|يَحْيَا.|He lives.|8:42
بعث|بعث|ب ع ث|فَعَلَ|verb|he raised|To raise or resurrect.|يَوْمَ يُبْعَثُونَ.|The Day they are raised.|7:14
قيامة|قيامة|ق و م|فِعَالَة|noun|resurrection|The Resurrection.|يَوْمَ الْقِيَامَةِ.|The Day of Resurrection.|2:85
ساعة|ساعة|س و ع|فَعَلَة|noun|Hour|The Hour.|إِنَّ السَّاعَةَ آتِيَةٌ.|Indeed the Hour is coming.|20:15
يوم|يوم|ي و م|فَعْل|noun|day|A day.|يَوْمِ الدِّينِ.|The Day of Judgment.|1:4
ليل|ليل|ل ي ل|فَعْل|noun|night|Night.|وَاللَّيْلِ إِذَا يَغْشَى.|By the night when it covers.|92:1
نهار|نهار|ن ه ر|فَعَال|noun|daytime|Daytime.|وَالنَّهَارِ إِذَا تَجَلَّى.|By the day when it appears.|92:2
صبح|صبح|ص ب ح|فُعْل|noun|morning|Morning.|وَالصُّبْحِ إِذَا أَسْفَرَ.|By the morning when it brightens.|74:34
مساء|مساء|م س ي|فَعَال|noun|evening|Evening.|بُكْرَةً وَأَصِيلًا.|Morning and evening.|33:42
شمس|شمس|ش م س|فَعْل|noun|sun|Sun.|وَالشَّمْسِ وَضُحَاهَا.|By the sun and its brightness.|91:1
قمر|قمر|ق م ر|فَعَل|noun|moon|Moon.|وَالْقَمَرِ إِذَا تَلَاهَا.|By the moon when it follows it.|91:2
نجم|نجم|ن ج م|فَعْل|noun|star|Star.|وَالنَّجْمِ إِذَا هَوَى.|By the star when it descends.|53:1
سماء|سماء|س م و|فَعَال|noun|sky; heaven|Sky or heaven.|رَبَّنَا الَّذِي أَعْطَىٰ كُلَّ شَيْءٍ خَلْقَهُ.|Our Lord is He who gave everything its form.|20:50
ارض|ارض|أ ر ض|فَعْل|noun|earth|Earth.|خَلَقَ السَّمَاوَاتِ وَالْأَرْضَ.|He created the heavens and the earth.|6:1
جبل|جبل|ج ب ل|فَعَل|noun|mountain|Mountain.|وَالْجِبَالَ أَوْتَادًا.|And the mountains as pegs.|78:7
بحر|بحر|ب ح ر|فَعْل|noun|sea|Sea.|وَالْبَحْرِ الْمَسْجُورِ.|By the sea set on fire.|52:6
نهر|نهر|ن ه ر|فَعَل|noun|river|River.|تَجْرِي مِنْ تَحْتِهَا الْأَنْهَارُ.|Rivers flow beneath them.|2:25
ماء|ماء|م و ه|فَعَل|noun|water|Water.|وَجَعَلْنَا مِنَ الْمَاءِ كُلَّ شَيْءٍ حَيٍّ.|We made from water every living thing.|21:30
مطر|مطر|م ط ر|فَعَل|noun|rain|Rain.|وَأَنْزَلْنَا مِنَ السَّمَاءِ مَاءً.|We sent down water from the sky.|23:18
ريح|ريح|ر و ح|فِعْل|noun|wind|Wind.|وَتَصْرِيفِ الرِّيَاحِ.|And the directing of the winds.|2:164
سحاب|سحاب|س ح ب|فَعَال|noun|cloud|Cloud.|وَالسَّحَابِ الْمُسَخَّرِ.|And the clouds controlled.|2:164
ظل|ظل|ظ ل ل|فِعْل|noun|shade|Shade.|وَظِلٍّ مَمْدُودٍ.|And extended shade.|56:30
نور_r|نور|ن و ر|فُعْل|noun|light|Light. Practice form.|اللَّهُ نُورُ السَّمَاوَاتِ.|Allah is the Light of the heavens.|24:35
نار_r|نار|ن و ر|فَعَل|noun|fire|Fire. Practice form.|النَّارُ.|The Fire.|2:24
تراب|تراب|ت ر ب|فُعَال|noun|dust; soil|Dust or soil.|خَلَقَهُ مِنْ تُرَابٍ.|He created him from dust.|3:59
طين|طين|ط ي ن|فِعْل|noun|clay|Clay.|إِنِّي خَالِقٌ بَشَرًا مِنْ طِينٍ.|I am creating a human from clay.|38:71
حجر|حجر|ح ج ر|فَعَل|noun|stone|Stone.|حِجَارَةً مِنْ سِجِّيلٍ.|Stones of baked clay.|105:4
حديد|حديد|ح د د|فَعِيل|noun|iron|Iron.|وَأَنْزَلْنَا الْحَدِيدَ.|And We sent down iron.|57:25
ذهب|ذهب|ذ ه ب|فَعَل|noun|gold|Gold.|أَسَاوِرَ مِنْ ذَهَبٍ.|Bracelets of gold.|18:31
فضة|فضة|ف ض ض|فِعْلَة|noun|silver|Silver.|وَحُلُّوا أَسَاوِرَ مِنْ فِضَّةٍ.|They will be adorned with bracelets of silver.|76:21
شجر|شجر|ش ج ر|فَعَل|noun|tree|Tree.|كَشَجَرَةٍ طَيِّبَةٍ.|Like a good tree.|14:24
زرع|زرع|ز ر ع|فَعْل|noun|crop|Crop.|يُخْرِجُ الزَّرْعَ.|He brings forth the crop.|32:27
ثمر|ثمر|ث م ر|فَعَل|noun|fruit|Fruit.|كُلُوا مِنْ ثَمَرِهِ.|Eat of its fruit.|6:141
نخل|نخل|ن خ ل|فَعْل|noun|date palm|Date palm.|وَالنَّخْلَ بَاسِقَاتٍ.|And tall date palms.|50:10
عنب|عنب|ع ن ب|فِعَل|noun|grape|Grape.|جَنَّاتٍ مِنْ أَعْنَابٍ.|Gardens of grapevines.|6:99
زيتون|زيتون|ز ي ت|فَيْعُول|noun|olive|Olive.|وَالتِّينِ وَالزَّيْتُونِ.|By the fig and the olive.|95:1
تين|تين|ت ي ن|فِعْل|noun|fig|Fig.|وَالتِّينِ.|By the fig.|95:1
رمان|رمان|ر م ن|فُعَّال|noun|pomegranate|Pomegranate.|فِيهِمَا فَاكِهَةٌ وَنَخْلٌ وَرُمَّانٌ.|In them are fruit, date palms, and pomegranates.|55:68
بقل|بقل|ب ق ل|فَعْل|noun|herb|Herb; vegetation.|مِنْ بَقْلِهَا.|From its herbs.|2:61
حب|حب|ح ب ب|فَعْل|noun|grain; love|Grain, or love by context.|حَبًّا.|Grain.|6:99
طعام|طعام|ط ع م|فَعَال|noun|food|Food.|وَيُطْعِمُونَ الطَّعَامَ.|And they give food.|76:8
شراب|شراب|ش ر ب|فَعَال|noun|drink|A drink.|شَرَابًا طَهُورًا.|A purifying drink.|76:21
لبن|لبن|ل ب ن|فَعَل|noun|milk|Milk.|لَبَنًا خَالِصًا.|Pure milk.|16:66
عسل|عسل|ع س ل|فَعَل|noun|honey|Honey.|فِيهِ شِفَاءٌ لِلنَّاسِ.|In it is healing for people.|16:69
خبز|خبز|خ ب ز|فُعْل|noun|bread|Bread.|أَحْمِلُ فَوْقَ رَأْسِي خُبْزًا.|I carry bread on my head.|12:36
لحم_r|لحم|ل ح م|فَعْل|noun|meat|Meat. Practice form.|لَحْمًا طَرِيًّا.|Fresh meat.|16:14
سمك|سمك|س م ك|فَعَل|noun|fish|Fish by context of sea provision.|لَحْمًا طَرِيًّا.|Fresh meat from the sea.|16:14
صيد|صيد|ص ي د|فَعْل|noun|game; catch|Hunting or catch.|أُحِلَّ لَكُمْ صَيْدُ الْبَحْرِ.|Lawful to you is the catch of the sea.|5:96
انعام|انعام|ن ع م|أَفْعَال|noun|livestock|Livestock.|وَالْأَنْعَامَ خَلَقَهَا.|And livestock He created them.|16:5
ابل|ابل|أ ب ل|فَعَل|noun|camel|Camel.|أَفَلَا يَنْظُرُونَ إِلَى الْإِبِلِ.|Do they not look at the camels?|88:17
بقر|بقر|ب ق ر|فَعَل|noun|cattle|Cattle.|إِنَّ الْبَقَرَ تَشَابَهَ عَلَيْنَا.|Indeed the cattle look alike to us.|2:70
غنم|غنم|غ ن م|فَعَل|noun|sheep; goats|Sheep or goats.|وَمِنَ الْغَنَمِ.|And of the sheep.|6:146
خيل|خيل|خ ي ل|فَعْل|noun|horses|Horses.|وَالْخَيْلَ وَالْبِغَالَ وَالْحَمِيرَ.|And horses, mules, and donkeys.|16:8
طير|طير|ط ي ر|فَعْل|noun|bird|Bird.|وَالطَّيْرَ مَحْشُورَةً.|And the birds assembled.|38:19
نحل|نحل|ن ح ل|فَعْل|noun|bee|Bee.|وَأَوْحَىٰ رَبُّكَ إِلَى النَّحْلِ.|And your Lord inspired the bee.|16:68
نمل|نمل|ن م ل|فَعْل|noun|ant|Ant.|قَالَتْ نَمْلَةٌ.|An ant said.|27:18
كلب|كلب|ك ل ب|فَعْل|noun|dog|Dog.|وَكَلْبُهُمْ بَاسِطٌ ذِرَاعَيْهِ.|And their dog stretching its forelegs.|18:18
حمار|حمار|ح م ر|فِعَال|noun|donkey|Donkey.|كَمَثَلِ الْحِمَارِ.|Like the example of a donkey.|62:5
ذئب|ذئب|ذ أ ب|فِعْل|noun|wolf|Wolf.|فَأَكَلَهُ الذِّئْبُ.|Then the wolf ate him.|12:17
فيل|فيل|ف ي ل|فِعْل|noun|elephant|Elephant.|أَلَمْ تَرَ كَيْفَ فَعَلَ رَبُّكَ بِأَصْحَابِ الْفِيلِ.|Have you not seen how your Lord dealt with the companions of the elephant?|105:1
بيت|بيت|ب ي ت|فَعْل|noun|house|House.|رَبَّ هٰذَا الْبَيْتِ.|Lord of this House.|106:3
دار|دار|د و ر|فَعَل|noun|home; abode|Home or abode.|دَارُ السَّلَامِ.|The home of peace.|6:127
مسجد|مسجد|س ج د|مَفْعِل|noun|mosque|Place of prostration.|مِنَ الْمَسْجِدِ الْحَرَامِ.|From the Sacred Mosque.|17:1
محراب|محراب|ح ر ب|مِفْعَال|noun|prayer niche|A prayer chamber or niche.|كُلَّمَا دَخَلَ عَلَيْهَا زَكَرِيَّا الْمِحْرَابَ.|Whenever Zakariyya entered the sanctuary.|3:37
باب|باب|ب و ب|فَعَل|noun|door; gate|Door or gate.|ادْخُلُوا الْبَابَ.|Enter the gate.|2:58
سور|سور|س و ر|فُعْل|noun|wall|Wall.|فَضُرِبَ بَيْنَهُمْ بِسُورٍ.|A wall will be placed between them.|57:13
سقف|سقف|س ق ف|فَعْل|noun|roof|Roof.|وَالسَّقْفِ الْمَرْفُوعِ.|By the raised canopy.|52:5
فراش|فراش|ف ر ش|فِعَال|noun|bed; resting place|A resting place.|الَّذِي جَعَلَ لَكُمُ الْأَرْضَ فِرَاشًا.|He who made the earth a resting place.|2:22
لباس|لباس|ل ب س|فِعَال|noun|clothing|Clothing.|هُنَّ لِبَاسٌ لَكُمْ.|They are clothing for you.|2:187
ثوب|ثوب|ث و ب|فَعْل|noun|garment|Garment.|وَثِيَابَكَ فَطَهِّرْ.|And purify your garments.|74:4
حرير|حرير|ح ر ر|فَعِيل|noun|silk|Silk.|وَلِبَاسُهُمْ فِيهَا حَرِيرٌ.|And their clothing therein is silk.|22:23
خاتم|خاتم|خ ت م|فَاعَل|noun|seal; ring|A seal.|خَاتَمَ النَّبِيِّينَ.|The seal of the prophets.|33:40
تاج|تاج|ت و ج|فَعَل|noun|crown|Crown by later usage; learn as royal adornment vocabulary support.|—|—|—|
سوق|سوق|س و ق|فُعْل|noun|market|Market.|يَمْشِي فِي الْأَسْوَاقِ.|He walks in the markets.|25:7
طريق|طريق|ط ر ق|فَعِيل|noun|path; road|A path.|طَرِيقَ جَهَنَّمَ.|The path of Hell.|4:169
صراط|صراط|ص ر ط|فِعَال|noun|path|A clear path.|اهْدِنَا الصِّرَاطَ الْمُسْتَقِيمَ.|Guide us to the straight path.|1:6
سبيل|سبيل|س ب ل|فَعِيل|noun|way|A way.|فِي سَبِيلِ اللَّهِ.|In the way of Allah.|2:154
مستقيم|مستقيم|ق و م|مُسْتَفْعِل|adjective|straight|Straight.|الصِّرَاطَ الْمُسْتَقِيمَ.|The straight path.|1:6
هدى_r|هدى|ه د ي|فُعَل|noun|guidance|Guidance. Practice form.|هُدًى لِلْمُتَّقِينَ.|Guidance for the mindful.|2:2
ضلال|ضلال|ض ل ل|فَعَال|noun|error|Going astray.|فِي ضَلَالٍ مُبِينٍ.|In clear error.|3:164
ضل|ضل|ض ل ل|فَعَلَ|verb|he went astray|To go astray.|وَلَا الضَّالِّينَ.|Nor of those who go astray.|1:7
رشد|رشد|ر ش د|فُعْل|noun|right guidance|Good judgment.|قَدْ تَبَيَّنَ الرُّشْدُ.|Right guidance has become clear.|2:256
غي|غي|غ و ي|فَعْل|noun|error; temptation|Error.|قَدْ تَبَيَّنَ الرُّشْدُ مِنَ الْغَيِّ.|Right guidance has become distinct from error.|2:256
هدى_v|هدى|ه د ي|فَعَلَ|verb|he guided|To guide.|اهْدِنَا.|Guide us.|1:6
اسلم|اسلم|س ل م|أَفْعَلَ|verb|he submitted|To submit.|أَسْلَمْتُ لِرَبِّ الْعَالَمِينَ.|I submit to the Lord of the worlds.|2:131
امن_v|امن|أ م ن|أَفْعَلَ|verb|he believed|To believe. Extra form.|آمَنَ الرَّسُولُ.|The Messenger believed.|2:285
كفر_r|كفر|ك ف ر|فَعَلَ|verb|he disbelieved|To deny. Practice.|كَفَرُوا بَعْدَ إِيمَانِهِمْ.|They denied after their faith.|3:86
شرك|شرك|ش ر ك|فَعَلَ|verb|he associated|To associate partners with Allah.|لَا تُشْرِكْ بِاللَّهِ.|Do not associate anything with Allah.|31:13
شرك_n|شرك|ش ر ك|فِعْل|noun|polytheism|Associating partners with Allah.|إِنَّ الشِّرْكَ لَظُلْمٌ عَظِيمٌ.|Indeed associating partners is a great wrong.|31:13
ظلم|ظلم|ظ ل م|فَعَلَ|verb|he wronged|To wrong.|وَمَا ظَلَمُونَا.|They did not wrong Us.|2:57
ظلم_n|ظلم|ظ ل م|فُعْل|noun|wrongdoing|Injustice or wrong.|إِنَّ الشِّرْكَ لَظُلْمٌ عَظِيمٌ.|Indeed shirk is a great wrong.|31:13
ظالم|ظالم|ظ ل م|فَاعِل|noun|wrongdoer|A wrongdoer.|وَاللَّهُ لَا يَهْدِي الْقَوْمَ الظَّالِمِينَ.|Allah does not guide the wrongdoing people.|2:258
عدل_v|عدل|ع د ل|فَعَلَ|verb|he was just|To act justly.|اعْدِلُوا هُوَ أَقْرَبُ لِلتَّقْوَىٰ.|Be just: it is nearer to taqwa.|5:8
قسط_v|اقسط|ق س ط|أَفْعَلَ|verb|he acted equitably|To act with equity.|إِنَّ اللَّهَ يُحِبُّ الْمُقْسِطِينَ.|Indeed Allah loves those who act equitably.|5:42
شهد_r|شهد|ش ه د|فَعِلَ|verb|he witnessed|To witness. Practice.|شُهَدَاءَ لِلَّهِ.|Witnesses for Allah.|5:8
شهيد|شهيد|ش ه د|فَعِيل|noun|witness|A witness.|وَكَفَىٰ بِاللَّهِ شَهِيدًا.|Allah is sufficient as a witness.|4:79
قاضي|قاضي|ق ض ي|فَاعِل|noun|judge|A judge by usage; Quranic root is qada.|فَاقْضِ مَا أَنْتَ قَاضٍ.|So decree what you decree.|20:72
قضى|قضى|ق ض ي|فَعَلَ|verb|he decreed|To decree or fulfill.|إِذَا قَضَىٰ أَمْرًا.|When He decrees a matter.|2:117
امر_n|امر|أ م ر|فَعْل|noun|matter; command|A matter or command.|إِذَا قَضَىٰ أَمْرًا.|When He decrees a matter.|2:117
نهي|نهي|ن ه ي|فَعْل|noun|prohibition|A prohibition.|وَيَنْهَىٰ عَنِ الْفَحْشَاءِ.|And He forbids immorality.|16:90
حلال|حلال|ح ل ل|فَعَال|adjective|lawful|Lawful.|حَلَالًا طَيِّبًا.|Lawful and good.|2:168
حرام|حرام|ح ر م|فَعَال|adjective|forbidden; sacred|Forbidden, or sacred by context.|هٰذَا حَلَالٌ وَهٰذَا حَرَامٌ.|This is lawful and this is forbidden.|16:116
طيب|طيب|ط ي ب|فَعِّل|adjective|good; pure|Good and wholesome.|كُلُوا مِنْ طَيِّبَاتِ.|Eat of the good things.|2:172
خبيث|خبيث|خ ب ث|فَعِيل|adjective|foul; bad|Foul or bad.|وَلَا تَتَبَدَّلُوا الْخَبِيثَ بِالطَّيِّبِ.|Do not exchange the bad for the good.|4:2
طهر|طهر|ط ه ر|فَعَلَ|verb|he purified|To purify.|إِنَّ اللَّهَ يُحِبُّ التَّوَّابِينَ وَيُحِبُّ الْمُتَطَهِّرِينَ.|Allah loves those who repent and those who purify themselves.|2:222
طهور|طهور|ط ه ر|فَعُول|adjective|purifying|Purifying.|مَاءً طَهُورًا.|Purifying water.|25:48
نجس|نجس|ن ج س|فَعَل|adjective|impure|Impure.|إِنَّمَا الْمُشْرِكُونَ نَجَسٌ.|The associators are impure (in the legal/ritual sense of the verse).|9:28
وضوء|وضوء|و ض أ|فُعُول|noun|ablution|Ablution by later usage; learn related purity verbs.|إِذَا قُمْتُمْ إِلَى الصَّلَاةِ فَاغْسِلُوا.|When you rise for prayer, wash.|5:6
غسل|غسل|غ س ل|فَعَلَ|verb|he washed|To wash.|فَاغْسِلُوا وُجُوهَكُمْ.|Wash your faces.|5:6
مسح|مسح|م س ح|فَعَلَ|verb|he wiped|To wipe.|وَامْسَحُوا بِرُءُوسِكُمْ.|Wipe your heads.|5:6
تيمم|تيمم|ي م م|تَفَعَّلَ|verb|he did dry ablution|To perform tayammum.|فَتَيَمَّمُوا صَعِيدًا طَيِّبًا.|Then seek clean earth.|5:6
سجد|سجد|س ج د|فَعَلَ|verb|he prostrated|To prostrate.|اسْجُدُوا.|Prostrate.|2:34
ركع|ركع|ر ك ع|فَعَلَ|verb|he bowed|To bow.|ارْكَعُوا.|Bow.|2:43
قام_صلاة|قام|ق و م|فَعَلَ|verb|he stood in prayer|To stand.|قُومُوا لِلَّهِ قَانِتِينَ.|Stand before Allah devoutly.|2:238
صام|صام|ص و م|فَعَلَ|verb|he fasted|To fast.|فَمَنْ شَهِدَ مِنْكُمُ الشَّهْرَ فَلْيَصُمْهُ.|Whoever witnesses the month, let him fast it.|2:185
صوم|صوم|ص و م|فَعْل|noun|fasting|Fasting.|كُتِبَ عَلَيْكُمُ الصِّيَامُ.|Fasting is prescribed for you.|2:183
زكاة|زكاة|ز ك و|فَعَالَة|noun|zakah|Purifying alms.|وَآتُوا الزَّكَاةَ.|And give zakah.|2:43
حج|حج|ح ج ج|فَعْل|noun|Hajj|Pilgrimage.|وَلِلَّهِ عَلَى النَّاسِ حِجُّ الْبَيْتِ.|Pilgrimage to the House is a duty to Allah.|3:97
عمرة|عمرة|ع م ر|فُعْلَة|noun|umrah|Lesser pilgrimage.|وَأَتِمُّوا الْحَجَّ وَالْعُمْرَةَ لِلَّهِ.|Complete Hajj and umrah for Allah.|2:196
طواف|طواف|ط و ف|فَعَال|noun|circling|Circling the Kaaba.|وَلْيَطَّوَّفُوا بِالْبَيْتِ الْعَتِيقِ.|Let them circle the Ancient House.|22:29
سعي|سعي|س ع ي|فَعْل|noun|striving; sa'i|Striving, or walking between Safa and Marwah.|إِنَّ الصَّفَا وَالْمَرْوَةَ.|Indeed Safa and Marwah.|2:158
صدقة|صدقة|ص د ق|فَعَلَة|noun|charity|Voluntary charity.|خُذْ مِنْ أَمْوَالِهِمْ صَدَقَةً.|Take charity from their wealth.|9:103
انفق|انفق|ن ف ق|أَفْعَلَ|verb|he spent|To spend in Allah's way.|الَّذِينَ يُنْفِقُونَ أَمْوَالَهُمْ.|Those who spend their wealth.|2:274
انفاق|انفاق|ن ف ق|إِفْعَال|noun|spending|Spending.|الْإِنْفَاقُ فِي سَبِيلِ اللَّهِ.|Spending in the way of Allah.|2:274
بخل|بخل|ب خ ل|فَعَلَ|verb|he was stingy|To withhold stingily.|الَّذِينَ يَبْخَلُونَ.|Those who are stingy.|3:180
بخيل|بخيل|ب خ ل|فَعِيل|adjective|stingy|Stingy.|فَإِنَّمَا يَبْخَلُ عَنْ نَفْسِهِ.|He is only stingy against himself.|47:38
كرم|كرم|ك ر م|فَعَلَ|verb|he honored|To honor.|وَلَقَدْ كَرَّمْنَا بَنِي آدَمَ.|We have honored the children of Adam.|17:70
عطاء|عطاء|ع ط و|فَعَال|noun|gift|A gift or grant.|عَطَاءً غَيْرَ مَجْذُوذٍ.|A gift without end.|11:108
وهب|وهب|و ه ب|فَعَلَ|verb|he granted|To grant.|رَبِّ هَبْ لِي.|My Lord, grant me.|3:38
رزق_v|رزق|ر ز ق|فَعَلَ|verb|he provided|To provide.|اللَّهُ يَرْزُقُ مَنْ يَشَاءُ.|Allah provides for whom He wills.|2:212
رازق|رازق|ر ز ق|فَاعِل|noun|provider|Provider.|وَاللَّهُ خَيْرُ الرَّازِقِينَ.|And Allah is the best of providers.|62:11
غنى|غنى|غ ن ي|فَعِلَ|verb|he was free of need|To be free of need.|وَاللَّهُ الْغَنِيُّ.|And Allah is Free of need.|2:263
غني|غني|غ ن ي|فَعِيل|adjective|rich; Self-sufficient|Rich, or Allah as Self-sufficient.|إِنَّ اللَّهَ هُوَ الْغَنِيُّ الْحَمِيدُ.|Indeed Allah is Free of need, Praiseworthy.|31:26
فقر|فقر|ف ق ر|فَعَلَ|noun|poverty|Poverty.|الشَّيْطَانُ يَعِدُكُمُ الْفَقْرَ.|Satan threatens you with poverty.|2:268
فقير|فقير|ف ق ر|فَعِيل|noun|poor person|A poor person.|إِنَّمَا الصَّدَقَاتُ لِلْفُقَرَاءِ.|Charities are for the poor.|9:60
مسكين|مسكين|س ك ن|مِفْعِيل|noun|needy person|A needy person.|أَوْ إِطْعَامُ مِسْكِينٍ.|Or feeding a needy person.|5:95
سائل|سائل|س أ ل|فَاعِل|noun|asker; beggar|One who asks.|وَأَمَّا السَّائِلَ فَلَا تَنْهَرْ.|As for the petitioner, do not repel him.|93:10
محروم|محروم|ح ر م|مَفْعُول|noun|deprived|One deprived of provision.|لِلسَّائِلِ وَالْمَحْرُومِ.|For the asker and the deprived.|51:19
يتيم_r|يتيم|ي ت م|فَعِيل|noun|orphan|Orphan. Practice.|فَأَمَّا الْيَتِيمَ فَلَا تَقْهَرْ.|As for the orphan, do not oppress.|93:9
ارملة|ارملة|ر م ل|أَفْعَلَة|noun|widow|Widow by later usage; related care vocabulary.|—|—|—|
اسير|اسير|أ س ر|فَعِيل|noun|captive|A captive.|وَيُطْعِمُونَ الطَّعَامَ عَلَىٰ حُبِّهِ مِسْكِينًا وَيَتِيمًا وَأَسِيرًا.|They give food, despite loving it, to the needy, the orphan, and the captive.|76:8
ضيف|ضيف|ض ي ف|فَعْل|noun|guest|Guest.|هَلْ أَتَاكَ حَدِيثُ ضَيْفِ إِبْرَاهِيمَ.|Has the story of Ibrahim's guests reached you?|51:24
جار|جار|ج و ر|فَاعِل|noun|neighbor|Neighbor.|وَالْجَارِ ذِي الْقُرْبَىٰ.|And the near neighbor.|4:36
صاحب|صاحب|ص ح ب|فَاعِل|noun|companion|Companion.|وَالصَّاحِبِ بِالْجَنْبِ.|And the companion at your side.|4:36
صديق|صديق|ص د ق|فَعِيل|noun|friend|A close friend.|أَوْ صَدِيقِكُمْ.|Or your friend.|24:61
عدو_r|عدو|ع د و|فَعُول|noun|enemy|Enemy. Practice.|وَلَا تَتَّبِعُوا خُطُوَاتِ الشَّيْطَانِ.|Do not follow the footsteps of Satan.|2:168
اخ|اخ|أ خ و|فَعْل|noun|brother|Brother.|إِنَّمَا الْمُؤْمِنُونَ إِخْوَةٌ.|The believers are brothers.|49:10
اخت|اخت|أ خ و|فُعْل|noun|sister|Sister.|أَوْ أُخْتٍ.|Or a sister.|4:12
اب|اب|أ ب و|فَعْل|noun|father|Father.|قَالَ يَا أَبَتِ.|He said: O my father.|12:4
ام|ام|أ م م|فَعْل|noun|mother|Mother.|وَوَصَّيْنَا الْإِنْسَانَ بِوَالِدَيْهِ.|We enjoined man concerning his parents.|29:8
والد|والد|و ل د|فَاعِل|noun|parent; father|A parent.|وَبِالْوَالِدَيْنِ إِحْسَانًا.|And goodness to parents.|2:83
والدة|والدة|و ل د|فَاعِلَة|noun|mother|A mother.|لَا تُضَارَّ وَالِدَةٌ.|No mother should be harmed.|2:233
ابن|ابن|ب ن ي|فَعْل|noun|son|Son.|عِيسَى ابْنُ مَرْيَمَ.|Isa son of Maryam.|2:87
ابنة|ابنة|ب ن ي|فِعْلَة|noun|daughter|Daughter.|بَنَاتِي.|My daughters.|11:78
ولد|ولد|و ل د|فَعَل|noun|child|A child.|لَا تُضَارَّ وَالِدَةٌ بِوَلَدِهَا.|No mother should be harmed through her child.|2:233
اهل|اهل|أ ه ل|فَعْل|noun|family; people|Family or people of a place.|أَهْلَ الْكِتَابِ.|People of the Book.|3:64
ال|ال|أ و ل|فَعْل|noun|family; kin|Family of a person.|آلَ إِبْرَاهِيمَ.|The family of Ibrahim.|3:33
زوج|زوج|ز و ج|فَعْل|noun|spouse|Spouse.|وَخَلَقَ مِنْهَا زَوْجَهَا.|And created from it its mate.|4:1
زوجة|زوجة|ز و ج|فَعْلَة|noun|wife|Wife by later usage; Quran often uses zawj.|—|—|—|
نكاح|نكاح|ن ك ح|فِعَال|noun|marriage|Marriage.|فَانْكِحُوا مَا طَابَ لَكُمْ.|Then marry those that please you.|4:3
طلاق|طلاق|ط ل ق|فَعَال|noun|divorce|Divorce.|الطَّلَاقُ مَرَّتَانِ.|Divorce is twice.|2:229
عدة|عدة|ع د د|فِعْلَة|noun|waiting period|The waiting period after divorce or widowhood.|فَمَا لَكُمْ عَلَيْهِنَّ مِنْ عِدَّةٍ.|Then there is no waiting period for you over them.|33:49
مهر|مهر|م ه ر|فَعْل|noun|dower|Dower by later legal usage; Quran uses sadaqah/ajr in this sense.|وَآتُوا النِّسَاءَ صَدُقَاتِهِنَّ.|Give women their bridal gifts.|4:4
رحم_kin|رحم|ر ح م|فَعِل|noun|womb; kinship|Womb or kinship tie.|وَاتَّقُوا اللَّهَ الَّذِي تَسَاءَلُونَ بِهِ وَالْأَرْحَامَ.|Fear Allah through whom you ask one another, and the wombs/kinship ties.|4:1
ميراث|ميراث|و ر ث|مِفْعَال|noun|inheritance|Inheritance.|وَلِلَّهِ مِيرَاثُ السَّمَاوَاتِ وَالْأَرْضِ.|To Allah belongs the inheritance of the heavens and earth.|3:180
ورث|ورث|و ر ث|فَعِلَ|verb|he inherited|To inherit.|وَوَرِثَ سُلَيْمَانُ دَاوُودَ.|And Sulayman inherited Dawud.|27:16
وصية_r|وصية|و ص ي|فَعِيلَة|noun|will|A bequest. Practice.|مِنْ بَعْدِ وَصِيَّةٍ.|After a bequest.|4:11
دين_debt|دين|د ي ن|فَعْل|noun|debt|A debt.|مِنْ بَعْدِ وَصِيَّةٍ يُوصِي بِهَا أَوْ دَيْنٍ.|After a bequest he makes or a debt.|4:11
قرض|قرض|ق ر ض|فَعْل|noun|loan|A loan.|مَنْ ذَا الَّذِي يُقْرِضُ اللَّهَ قَرْضًا حَسَنًا.|Who is it that will loan Allah a goodly loan?|2:245
رهن|رهن|ر ه ن|فَعْل|noun|pledge|A pledge or security.|فَرِهَانٌ مَقْبُوضَةٌ.|Then a pledge taken in hand.|2:283
امانة|امانة|أ م ن|فَعَالَة|noun|trust|A trust.|إِنَّ اللَّهَ يَأْمُرُكُمْ أَنْ تُؤَدُّوا الْأَمَانَاتِ.|Indeed Allah commands you to render trusts.|4:58
ادى|ادى|أ د ي|فَعَّلَ|verb|he rendered|To deliver or fulfill.|أَنْ تُؤَدُّوا الْأَمَانَاتِ إِلَىٰ أَهْلِهَا.|That you render trusts to their owners.|4:58
خان|خان|خ و ن|فَعَلَ|verb|he betrayed|To betray.|لَا تَخُونُوا اللَّهَ وَالرَّسُولَ.|Do not betray Allah and the Messenger.|8:27
خيانة|خيانة|خ و ن|فِعَالَة|noun|betrayal|Betrayal.|وَإِمَّا تَخَافَنَّ مِنْ قَوْمٍ خِيَانَةً.|If you fear betrayal from a people.|8:58
عهد|عهد|ع ه د|فَعْل|noun|covenant|A covenant.|وَأَوْفُوا بِعَهْدِ اللَّهِ.|Fulfill the covenant of Allah.|16:91
ميثاق|ميثاق|و ث ق|مِفْعَال|noun|solemn pact|A firm covenant.|وَأَخَذْنَا مِنْكُمْ مِيثَاقًا غَلِيظًا.|And We took from you a solemn covenant.|4:21
وعد|وعد|و ع د|فَعَلَ|verb|he promised|To promise.|إِنَّ وَعْدَ اللَّهِ حَقٌّ.|Indeed the promise of Allah is true.|10:55
وعد_n|وعد|و ع د|فَعْل|noun|promise|A promise.|وَعْدَ اللَّهِ.|The promise of Allah.|4:122
اوفى|اوفى|و ف ي|أَفْعَلَ|verb|he fulfilled|To fulfill.|أَوْفُوا بِالْعُقُودِ.|Fulfill contracts.|5:1
عقد|عقد|ع ق د|فَعْل|noun|contract|A contract.|أَوْفُوا بِالْعُقُودِ.|Fulfill contracts.|5:1
يمين|يمين|ي م ن|فَعِيل|noun|oath; right hand|An oath, or the right hand.|لَا يُؤَاخِذُكُمُ اللَّهُ بِاللَّغْوِ فِي أَيْمَانِكُمْ.|Allah does not take you to task for thoughtless oaths.|2:225
حلف|حلف|ح ل ف|فَعَلَ|verb|he swore|To swear an oath.|يَحْلِفُونَ بِاللَّهِ.|They swear by Allah.|9:56
نذر|نذر|ن ذ ر|فَعَلَ|verb|he vowed|To vow.|إِنِّي نَذَرْتُ لِلرَّحْمٰنِ صَوْمًا.|I have vowed a fast to the Most Merciful.|19:26
نذر_n|نذر|ن ذ ر|فَعْل|noun|vow|A vow.|يُوفُونَ بِالنَّذْرِ.|They fulfill the vow.|76:7
صدق_pledge|صدق|ص د ق|فَعَلَ|verb|he was true to|To be true to a promise.|رِجَالٌ صَدَقُوا مَا عَاهَدُوا اللَّهَ عَلَيْهِ.|Men who were true to what they promised Allah.|33:23
كذب_r|كذب|ك ذ ب|فَعِلَ|verb|he lied|To lie. Practice.|وَيْلٌ يَوْمَئِذٍ لِلْمُكَذِّبِينَ.|Woe that Day to the deniers.|77:15
نفاق|نفاق|ن ف ق|فِعَال|noun|hypocrisy|Hypocrisy.|هُمْ لِلْكُفْرِ يَوْمَئِذٍ أَقْرَبُ مِنْهُمْ لِلْإِيمَانِ.|They were nearer to disbelief than faith that day.|3:167
منافق|منافق|ن ف ق|مُفَاعِل|noun|hypocrite|A hypocrite.|إِنَّ الْمُنَافِقِينَ فِي الدَّرْكِ الْأَسْفَلِ.|Indeed the hypocrites are in the lowest depths.|4:145
رياء|رياء|ر أ ي|فِعَال|noun|showing off|Doing deeds to be seen.|الَّذِينَ هُمْ يُرَاءُونَ.|Those who make show.|107:6
سمعة|سمعة|س م ع|فُعْلَة|noun|reputation-seeking|Seeking reputation. Ethics vocabulary.|—|—|—|
كبر|كبر|ك ب ر|فَعَلَ|verb|he was proud|To be arrogant.|اسْتَكْبَرُوا.|They were arrogant.|2:34
كبر_n|كبر|ك ب ر|فِعْل|noun|arrogance|Arrogance.|إِنْ فِي صُدُورِهِمْ إِلَّا كِبْرٌ.|There is nothing in their chests except pride.|40:56
متكبر|متكبر|ك ب ر|مُتَفَعِّل|adjective|arrogant|Arrogant.|إِنَّهُ لَا يُحِبُّ الْمُسْتَكْبِرِينَ.|Indeed He does not love the arrogant.|16:23
تواضع|تواضع|و ض ع|تَفَاعُل|noun|humility|Humility. Ethics vocabulary tied to lowering oneself.|وَاخْفِضْ جَنَاحَكَ.|Lower your wing (be humble).|15:88
خفض|خفض|خ ف ض|فَعَلَ|verb|he lowered|To lower.|وَاخْفِضْ لَهُمَا جَنَاحَ الذُّلِّ.|Lower to them the wing of humility.|17:24
ذل|ذل|ذ ل ل|فُعْل|noun|humility; lowliness|Humility, or humiliation by context.|أَذِلَّةٍ عَلَى الْمُؤْمِنِينَ.|Humble toward the believers.|5:54
عزة|عزة|ع ز ز|فِعْلَة|noun|honor; might|Honor and might.|وَلِلَّهِ الْعِزَّةُ.|To Allah belongs honor.|63:8
كرامة|كرامة|ك ر م|فَعَالَة|noun|dignity|Dignity.|وَلَقَدْ كَرَّمْنَا بَنِي آدَمَ.|We have honored the children of Adam.|17:70
حياء|حياء|ح ي ي|فَعَال|noun|modesty; shame|Modesty.|فَجَاءَتْهُ إِحْدَاهُمَا تَمْشِي عَلَى اسْتِحْيَاءٍ.|Then one of the two women came walking with shyness.|28:25
عفة|عفة|ع ف ف|فِعْلَة|noun|chastity|Chastity.|وَلْيَسْتَعْفِفِ الَّذِينَ لَا يَجِدُونَ نِكَاحًا.|Let those who cannot marry keep chaste.|24:33
غض|غض|غ ض ض|فَعَلَ|verb|he lowered gaze|To lower the gaze.|قُلْ لِلْمُؤْمِنِينَ يَغُضُّوا مِنْ أَبْصَارِهِمْ.|Tell the believing men to lower their gaze.|24:30
ستر|ستر|س ت ر|فَعَلَ|verb|he covered|To cover or conceal modestly.|وَلْيَضْرِبْنَ بِخُمُرِهِنَّ.|Let them draw their veils.|24:31
حفظ|حفظ|ح ف ظ|فَعِلَ|verb|he guarded|To guard.|وَالْحَافِظِينَ فُرُوجَهُمْ.|And those who guard their chastity.|23:5
حافظ|حافظ|ح ف ظ|فَاعِل|noun|guardian; keeper|One who guards.|إِنَّا نَحْنُ نَزَّلْنَا الذِّكْرَ وَإِنَّا لَهُ لَحَافِظُونَ.|Indeed We sent down the Reminder, and We are its guardians.|15:9
رقيب|رقيب|ر ق ب|فَعِيل|adjective|Watcher|Watchful.|إِنَّ اللَّهَ كَانَ عَلَيْكُمْ رَقِيبًا.|Indeed Allah is ever Watchful over you.|4:1
حفيظ|حفيظ|ح ف ظ|فَعِيل|adjective|Preserver|Preserver.|إِنَّ رَبِّي عَلَىٰ كُلِّ شَيْءٍ حَفِيظٌ.|Indeed my Lord is Guardian over all things.|11:57
وكيل_r|وكيل|و ك ل|فَعِيل|noun|trustee|Trustee. Practice.|حَسْبُنَا اللَّهُ.|Allah is sufficient for us.|3:173
حسب|حسب|ح س ب|فَعْل|noun|sufficiency; reckoning|Sufficiency or reckoning.|حَسْبُنَا اللَّهُ.|Allah is sufficient for us.|3:173
كفى|كفى|ك ف ي|فَعَلَ|verb|he sufficed|To suffice.|وَكَفَىٰ بِاللَّهِ وَكِيلًا.|And Allah is sufficient as trustee.|4:81
توكل|توكل|و ك ل|تَفَعُّل|noun|reliance|Reliance on Allah.|وَعَلَى اللَّهِ فَلْيَتَوَكَّلِ الْمُؤْمِنُونَ.|And upon Allah let the believers rely.|3:122
توكل_v|توكل|و ك ل|تَفَعَّلَ|verb|he relied|To rely.|وَتَوَكَّلْ عَلَى اللَّهِ.|And rely upon Allah.|3:159
يقين|يقين|ي ق ن|فَعِيل|noun|certainty|Certainty.|وَاعْبُدْ رَبَّكَ حَتَّىٰ يَأْتِيَكَ الْيَقِينُ.|Worship your Lord until certainty comes to you.|15:99
ايقن|ايقن|ي ق ن|أَفْعَلَ|verb|he was certain|To be certain.|وَبِالْآخِرَةِ هُمْ يُوقِنُونَ.|And of the Hereafter they are certain.|2:4
شك|شك|ش ك ك|فَعْل|noun|doubt|Doubt.|أَفِي اللَّهِ شَكٌّ.|Is there doubt about Allah?|14:10
ريب|ريب|ر ي ب|فَعْل|noun|doubt; suspicion|Doubt.|ذٰلِكَ الْكِتَابُ لَا رَيْبَ فِيهِ.|This is the Book; there is no doubt in it.|2:2
ظن|ظن|ظ ن ن|فَعَلَ|verb|he assumed|To assume or think.|إِنَّ الظَّنَّ لَا يُغْنِي مِنَ الْحَقِّ شَيْئًا.|Indeed assumption does not avail against the truth at all.|10:36
علم_v|علم|ع ل م|فَعِلَ|verb|he knew|To know. Practice.|اللَّهُ يَعْلَمُ.|Allah knows.|2:77
جهل|جهل|ج ه ل|فَعِلَ|verb|he was ignorant|To be ignorant.|إِنِّي أَعِظُكَ أَنْ تَكُونَ مِنَ الْجَاهِلِينَ.|I advise you lest you be of the ignorant.|11:46
جاهل|جاهل|ج ه ل|فَاعِل|noun|ignorant person|An ignorant person.|وَأَعْرِضْ عَنِ الْجَاهِلِينَ.|And turn away from the ignorant.|7:199
حلم_r|حلم|ح ل م|فِعْل|noun|forbearance|Forbearance. Practice.|إِنَّ إِبْرَاهِيمَ لَأَوَّاهٌ حَلِيمٌ.|Indeed Ibrahim was tender-hearted, forbearing.|9:114
غضب|غضب|غ ض ب|فَعَلَ|verb|he became angry|To become angry.|غَيْرِ الْمَغْضُوبِ عَلَيْهِمْ.|Not of those who earned anger.|1:7
غضب_n|غضب|غ ض ب|فَعَل|noun|anger|Anger.|وَبَاءُوا بِغَضَبٍ مِنَ اللَّهِ.|They returned with anger from Allah.|2:61
كظم|كظم|ك ظ م|فَعَلَ|verb|he restrained anger|To restrain anger.|وَالْكَاظِمِينَ الْغَيْظَ.|And those who restrain anger.|3:134
غيظ|غيظ|غ ي ظ|فَعْل|noun|rage|Rage.|قُلْ مُوتُوا بِغَيْظِكُمْ.|Say: Die in your rage.|3:119
حسد|حسد|ح س د|فَعَلَ|verb|he envied|To envy.|وَمِنْ شَرِّ حَاسِدٍ إِذَا حَسَدَ.|And from the evil of an envier when he envies.|113:5
حسد_n|حسد|ح س د|فَعَل|noun|envy|Envy.|حَسَدًا مِنْ عِنْدِ أَنْفُسِهِمْ.|Out of envy from themselves.|2:109
غل|غل|غ ل ل|فِعْل|noun|rancor|Rancor in the heart.|وَنَزَعْنَا مَا فِي صُدُورِهِمْ مِنْ غِلٍّ.|We remove whatever rancor is in their hearts.|7:43
حقد|حقد|ح ق د|فِعْل|noun|hatred|Deep hatred. Ethics vocabulary.|—|—|—|
بغض|بغض|ب غ ض|فُعْل|noun|hatred|Hatred.|وَأَلْقَيْنَا بَيْنَهُمُ الْعَدَاوَةَ وَالْبَغْضَاءَ.|We cast among them enmity and hatred.|5:64
عداوة|عداوة|ع د و|فَعَالَة|noun|enmity|Enmity.|الْعَدَاوَةَ وَالْبَغْضَاءَ.|Enmity and hatred.|5:91
حب_n|حب|ح ب ب|فُعْل|noun|love|Love.|وَالَّذِينَ آمَنُوا أَشَدُّ حُبًّا لِلَّهِ.|Those who believe are stronger in love for Allah.|2:165
احب|احب|ح ب ب|أَفْعَلَ|verb|he loved|To love.|إِنَّ اللَّهَ يُحِبُّ الْمُتَّقِينَ.|Indeed Allah loves the mindful.|3:76
ود|ود|و د د|فُعْل|noun|affection|Affection.|سَيَجْعَلُ لَهُمُ الرَّحْمٰنُ وُدًّا.|The Most Merciful will appoint affection for them.|19:96
مودة|مودة|و د د|مَفْعَلَة|noun|love; affection|Affection between people.|وَجَعَلَ بَيْنَكُمْ مَوَدَّةً وَرَحْمَةً.|And He placed between you affection and mercy.|30:21
رحمة_r|رحمة|ر ح م|فَعْلَة|noun|mercy|Mercy. Practice.|وَرَحْمَةٌ لِلْمُؤْمِنِينَ.|And a mercy for the believers.|17:82
رأفة_r|رأفة|ر أ ف|فَعْلَة|noun|kindness|Kindness. Practice.|رَأْفَةٌ وَرَحْمَةٌ.|Kindness and mercy.|57:27
رفق|رفق|ر ف ق|فِعْل|noun|gentleness|Gentleness.|إِنَّ اللَّهَ رَفِيقٌ.|Allah is Gentle (as in well-known teaching); learn the quality.|—|—|—|
لين_r|لين|ل ي ن|فَعِيل|adjective|gentle|Gentle. Practice.|فَقُولَا لَهُ قَوْلًا لَيِّنًا.|Speak to him a gentle word.|20:44
شدة|شدة|ش د د|فِعْلَة|noun|hardship; severity|Hardship or severity.|فَإِنَّ مَعَ الْعُسْرِ يُسْرًا.|Indeed with hardship comes ease.|94:5
عسر|عسر|ع س ر|فُعْل|noun|hardship|Hardship.|سَيَجْعَلُ اللَّهُ بَعْدَ عُسْرٍ يُسْرًا.|Allah will bring ease after hardship.|65:7
يسر|يسر|ي س ر|فُعْل|noun|ease|Ease.|يُرِيدُ اللَّهُ بِكُمُ الْيُسْرَ.|Allah wants ease for you.|2:185
ضيق|ضيق|ض ي ق|فَعَلَ|verb|it became tight|To become constricted.|وَضَاقَتْ عَلَيْكُمُ الْأَرْضُ.|And the earth became tight for you.|9:25
فرج|فرج|ف ر ج|فَعَل|noun|relief|Relief.|وَمَنْ يَتَّقِ اللَّهَ يَجْعَلْ لَهُ مَخْرَجًا.|Whoever fears Allah, He will make a way out.|65:2
مخرج|مخرج|خ ر ج|مَفْعَل|noun|way out|A way out.|يَجْعَلْ لَهُ مَخْرَجًا.|He will make for him a way out.|65:2
فرج_v|فرج|ف ر ج|فَعَلَ|verb|he relieved|To relieve. Related to faraj.|اللَّهُمَّ فَرِّجْ.|O Allah, grant relief.|—|—|—|
بلاء|بلاء|ب ل و|فَعَال|noun|trial|A trial.|وَفِي ذٰلِكُمْ بَلَاءٌ مِنْ رَبِّكُمْ عَظِيمٌ.|And in that was a great trial from your Lord.|2:49
فتنة|فتنة|ف ت ن|فِعْلَة|noun|trial; temptation|Trial or temptation.|وَالْفِتْنَةُ أَشَدُّ مِنَ الْقَتْلِ.|Trial/persecution is worse than killing.|2:191
ابتلى|ابتلى|ب ل و|افْتَعَلَ|verb|he tested|To test.|لِيَبْلُوَكُمْ.|So that He may test you.|5:48
صبر_v|صبر|ص ب ر|فَعَلَ|verb|he was patient|To be patient.|وَاصْبِرْ.|And be patient.|16:127
اصطبر|اصطبر|ص ب ر|افْتَعَلَ|verb|he persevered|To persevere.|وَاصْطَبِرْ لِعِبَادَتِهِ.|And persevere in His worship.|19:65
جزع|جزع|ج ز ع|فَعَلَ|verb|he despaired impatiently|To lose patience.|سَوَاءٌ عَلَيْنَا أَجَزِعْنَا أَمْ صَبَرْنَا.|It is the same whether we despair or are patient.|14:21
يأس|يأس|ي أ س|فَعَلَ|verb|he despaired|To despair.|لَا تَيْأَسُوا مِنْ رَوْحِ اللَّهِ.|Do not despair of Allah's relief.|12:87
قنط|قنط|ق ن ط|فَعَلَ|verb|he despaired|To despair.|لَا تَقْنَطُوا مِنْ رَحْمَةِ اللَّهِ.|Do not despair of Allah's mercy.|39:53
امل|امل|أ م ل|فَعَل|noun|hope|Hope.|وَيَرْجُونَ رَحْمَتَهُ.|And they hope for His mercy.|17:57
رجاء|رجاء|ر ج و|فَعَال|noun|hope|Hope.|مَنْ كَانَ يَرْجُو لِقَاءَ اللَّهِ.|Whoever hopes to meet Allah.|29:5
رجا|رجا|ر ج و|فَعَلَ|verb|he hoped|To hope.|يَرْجُونَ تِجَارَةً.|They hope for a trade.|35:29
خوف|خوف|خ و ف|فَعْل|noun|fear|Fear.|فَلَا خَوْفٌ عَلَيْهِمْ.|There will be no fear upon them.|2:38
خشية|خشية|خ ش ي|فَعْلَة|noun|awe|Reverent fear.|إِنَّمَا يَخْشَى اللَّهَ مِنْ عِبَادِهِ الْعُلَمَاءُ.|Only those of His servants who have knowledge fear Allah.|35:28
خشي|خشي|خ ش ي|فَعِلَ|verb|he feared with awe|To fear with reverence.|وَاخْشَوْنِ.|And fear Me.|2:150
رهبة|رهبة|ر ه ب|فَعْلَة|noun|dread|Dread or awe.|وَإِيَّايَ فَارْهَبُونِ.|And fear Me alone.|2:40
امن_n|امن|أ م ن|فَعْل|noun|safety|Security.|وَآمَنَهُمْ مِنْ خَوْفٍ.|And He made them safe from fear.|106:4
سلام_r|سلام|س ل م|فَعَال|noun|peace|Peace. Practice.|دَارُ السَّلَامِ.|The home of peace.|6:127
حرب|حرب|ح ر ب|فَعْل|noun|war|War.|فَأْذَنُوا بِحَرْبٍ مِنَ اللَّهِ.|Then be informed of war from Allah.|2:279
قتال|قتال|ق ت ل|فِعَال|noun|fighting|Fighting.|كُتِبَ عَلَيْكُمُ الْقِتَالُ.|Fighting is prescribed for you.|2:216
قتل|قتل|ق ت ل|فَعَلَ|verb|he killed|To kill.|وَلَا تَقْتُلُوا النَّفْسَ.|Do not kill the soul.|6:151
نفس_kill|نفس|ن ف س|فَعْل|noun|life; soul|A human life. Practice in legal context.|مَنْ قَتَلَ نَفْسًا.|Whoever kills a soul.|5:32
قصاص|قصاص|ق ص ص|فِعَال|noun|retaliation; legal equality|Just requital.|وَلَكُمْ فِي الْقِصَاصِ حَيَاةٌ.|And there is life for you in legal retribution.|2:179
دية|دية|و د ي|فِعْلَة|noun|blood money|Compensation.|فَدِيَةٌ مُسَلَّمَةٌ إِلَىٰ أَهْلِهِ.|Then compensation delivered to his family.|4:92
عفو_r|عفو|ع ف و|فَعْل|noun|pardon|Pardon. Practice.|فَمَنْ عُفِيَ لَهُ.|Then whoever is pardoned.|2:178
صفح_r|صفح|ص ف ح|فَعْل|noun|overlook|Overlooking. Practice.|فَاصْفَحِ الصَّفْحَ الْجَمِيلَ.|Overlook with gracious overlooking.|15:85
جميل|جميل|ج م ل|فَعِيل|adjective|beautiful|Beautiful.|صَبْرٌ جَمِيلٌ.|Beautiful patience.|12:18
صبر_جميل|صبر جميل|ص ب ر|فَعْل|phrase|beautiful patience|Patient endurance without complaint.|فَصَبْرٌ جَمِيلٌ.|So beautiful patience.|12:18
هجر|هجر|ه ج ر|فَعَلَ|verb|he emigrated; forsook|To emigrate or forsake.|وَاهْجُرْهُمْ هَجْرًا جَمِيلًا.|And forsake them with gracious forsaking.|73:10
هجرة|هجرة|ه ج ر|فِعْلَة|noun|emigration|Emigration.|وَالَّذِينَ هَاجَرُوا.|And those who emigrated.|2:218
جهاد|جهاد|ج ه د|فِعَال|noun|striving|Striving.|وَجَاهِدُوا فِي اللَّهِ حَقَّ جِهَادِهِ.|And strive for Allah with the striving due to Him.|22:78
جاهد|جاهد|ج ه د|فَاعَلَ|verb|he strove|To strive.|وَجَاهَدُوا بِأَمْوَالِهِمْ وَأَنْفُسِهِمْ.|And they strove with their wealth and lives.|8:72
سعي_v|سعى|س ع ي|فَعَلَ|verb|he strove|To strive or walk quickly.|وَأَنْ لَيْسَ لِلْإِنْسَانِ إِلَّا مَا سَعَىٰ.|And that man has nothing except what he strives for.|53:39
عمل_r|عمل|ع م ل|فَعَل|noun|deed|Deed. Practice.|إِنَّا لَا نُضِيعُ أَجْرَ مَنْ أَحْسَنَ عَمَلًا.|We do not waste the reward of one who does good work.|18:30
كسب|كسب|ك س ب|فَعَلَ|verb|he earned|To earn.|لَهَا مَا كَسَبَتْ.|It will have what it earned.|2:286
كسب_n|كسب|ك س ب|فَعْل|noun|earning|What one earns.|بِمَا كَسَبَتْ أَيْدِيهِمْ.|Because of what their hands earned.|30:41
جزاء_r|جزاء|ج ز ي|فَعَال|noun|recompense|Recompense. Practice.|جَزَاءً وِفَاقًا.|A fitting recompense.|78:26
حساب_r|حساب|ح س ب|فِعَال|noun|reckoning|Reckoning. Practice.|يَوْمَ يَقُومُ الْحِسَابُ.|The Day the reckoning is established.|14:41
ميزان_r|ميزان|و ز ن|مِفْعَال|noun|scale|Scale. Practice.|وَنَضَعُ الْمَوَازِينَ الْقِسْطَ.|We set the scales of justice.|21:47
ثقل|ثقل|ث ق ل|فَعَلَ|verb|it was heavy|To be heavy.|فَمَنْ ثَقُلَتْ مَوَازِينُهُ.|Whoever's scales are heavy.|7:8
خف|خف|خ ف ف|فَعَلَ|verb|it was light|To be light.|وَمَنْ خَفَّتْ مَوَازِينُهُ.|Whoever's scales are light.|7:9
ذرة|ذرة|ذ ر ر|فَعْلَة|noun|atom; tiny weight|A tiny weight.|مِثْقَالَ ذَرَّةٍ.|An atom's weight.|99:7
مثقال|مثقال|ث ق ل|مِفْعَال|noun|weight|A weight.|مِثْقَالَ ذَرَّةٍ خَيْرًا.|An atom's weight of good.|99:7
خير_r|خير|خ ي ر|فَعْل|noun|good|Good. Practice.|فَمَنْ يَعْمَلْ مِثْقَالَ ذَرَّةٍ خَيْرًا يَرَهُ.|Whoever does an atom's weight of good will see it.|99:7
شر_r|شر|ش ر ر|فَعْل|noun|evil|Evil. Practice.|وَمَنْ يَعْمَلْ مِثْقَالَ ذَرَّةٍ شَرًّا يَرَهُ.|Whoever does an atom's weight of evil will see it.|99:8
رأى|رأى|ر أ ي|فَعَلَ|verb|he saw|To see.|يَرَهُ.|He will see it.|99:7
نظر|نظر|ن ظ ر|فَعَلَ|verb|he looked|To look.|فَلْيَنْظُرِ الْإِنْسَانُ.|Let man look.|80:24
بصر_v|ابصر|ب ص ر|أَفْعَلَ|verb|he perceived|To perceive.|أَفَلَا تُبْصِرُونَ.|Will you not see?|51:21
سمع_v|سمع|س م ع|فَعِلَ|verb|he heard|To hear. Practice.|سَمِعْنَا وَأَطَعْنَا.|We hear and we obey.|2:285
اطاع|اطاع|ط و ع|أَفْعَلَ|verb|he obeyed|To obey.|أَطِيعُوا اللَّهَ وَأَطِيعُوا الرَّسُولَ.|Obey Allah and obey the Messenger.|4:59
عصى|عصى|ع ص ي|فَعَلَ|verb|he disobeyed|To disobey.|وَمَنْ يَعْصِ اللَّهَ وَرَسُولَهُ.|Whoever disobeys Allah and His Messenger.|4:14
معصية|معصية|ع ص ي|مَفْعِلَة|noun|disobedience|Disobedience.|وَمَعْصِيَتِ الرَّسُولِ.|And disobedience to the Messenger.|58:8
طاعة|طاعة|ط و ع|فَعَالَة|noun|obedience|Obedience.|طَاعَةٌ وَقَوْلٌ مَعْرُوفٌ.|Obedience and a fair word.|47:21
امر_v|امر|أ م ر|فَعَلَ|verb|he commanded|To command. Practice.|يَأْمُرُونَ بِالْمَعْرُوفِ.|They command what is right.|3:104
معروف|معروف|ع ر ف|مَفْعُول|noun|what is right|What is recognized as good.|وَأْمُرْ بِالْمَعْرُوفِ.|And command what is right.|31:17
منكر_r|منكر|ن ك ر|مُفْعَل|noun|wrong|Wrong. Practice.|وَانْهَ عَنِ الْمُنْكَرِ.|And forbid wrong.|31:17
نهى_r|نهى|ن ه ي|فَعَلَ|verb|he forbade|To forbid. Practice.|وَيَنْهَوْنَ عَنِ الْمُنْكَرِ.|And they forbid wrong.|3:104
نصح|نصح|ن ص ح|فَعَلَ|verb|he advised sincerely|To give sincere advice.|وَأَنْصَحُ لَكُمْ.|And I advise you.|7:62
نصيحة|نصيحة|ن ص ح|فَعِيلَة|noun|sincere advice|Sincere counsel.|نَصَحُوا لِلَّهِ وَرَسُولِهِ.|They were sincere to Allah and His Messenger.|9:91
تواصى|تواصى|و ص ي|تَفَاعَلَ|verb|they enjoined one another|To mutually enjoin.|وَتَوَاصَوْا بِالْحَقِّ وَتَوَاصَوْا بِالصَّبْرِ.|And they enjoined one another to truth and patience.|103:3
حق_r|حق|ح ق ق|فَعْل|noun|truth|Truth. Practice.|وَتَوَاصَوْا بِالْحَقِّ.|And they enjoined one another to truth.|103:3
عصر|عصر|ع ص ر|فَعْل|noun|time; afternoon|Time, or the declining day.|وَالْعَصْرِ.|By time.|103:1
خسر|خسر|خ س ر|فَعَلَ|verb|he lost|To lose.|إِنَّ الْإِنْسَانَ لَفِي خُسْرٍ.|Indeed man is in loss.|103:2
خسران|خسران|خ س ر|فُعْلَان|noun|loss|Loss.|ذٰلِكَ هُوَ الْخُسْرَانُ الْمُبِينُ.|That is the clear loss.|22:11
ربح|ربح|ر ب ح|فَعِلَ|verb|he profited|To profit.|فَمَا رَبِحَتْ تِجَارَتُهُمْ.|Their trade did not profit.|2:16
فلح|فلح|ف ل ح|فَعَلَ|verb|he succeeded|To succeed.|قَدْ أَفْلَحَ مَنْ زَكَّاهَا.|He has succeeded who purifies it.|91:9
فلاح|فلاح|ف ل ح|فَعَال|noun|success|Success.|حَيَّ عَلَى الْفَلَاحِ.|Come to success.|—|—|—|
فوز_r|فوز|ف و ز|فَعْل|noun|success|True success. Practice.|ذٰلِكَ هُوَ الْفَوْزُ الْعَظِيمُ.|That is the great success.|9:72
نجاة|نجاة|ن ج و|فَعَالَة|noun|salvation|Rescue.|يَا قَوْمِ مَا لِي أَدْعُوكُمْ إِلَى النَّجَاةِ.|O my people, why do I call you to salvation?|40:41
نجا|نجا|ن ج و|فَعَلَ|verb|he was saved|To be saved.|فَأَنْجَيْنَاهُ.|Then We saved him.|7:64
هلك|هلك|ه ل ك|فَعَلَ|verb|he perished|To perish.|لِيَهْلِكَ مَنْ هَلَكَ عَنْ بَيِّنَةٍ.|So that whoever perishes may perish upon evidence.|8:42
هالك|هالك|ه ل ك|فَاعِل|adjective|perishing|Perishing.|كُلُّ شَيْءٍ هَالِكٌ إِلَّا وَجْهَهُ.|Everything is perishing except His Face.|28:88
باقي|باقي|ب ق ي|فَاعِل|adjective|remaining|Remaining.|وَيَبْقَىٰ وَجْهُ رَبِّكَ.|And the Face of your Lord remains.|55:27
خلود|خلود|خ ل د|فُعُول|noun|eternity|Abiding forever.|جَنَّاتِ عَدْنٍ خَالِدِينَ فِيهَا.|Gardens of Eden, abiding therein.|9:72
خالد|خالد|خ ل د|فَاعِل|adjective|abiding|Abiding.|خَالِدِينَ فِيهَا أَبَدًا.|Abiding therein forever.|4:57
ابد|ابد|أ ب د|فَعَل|noun|forever|Forever.|أَبَدًا.|Forever.|4:57
اول|اول|أ و ل|فَعَّل|adjective|first|First.|هُوَ الْأَوَّلُ وَالْآخِرُ.|He is the First and the Last.|57:3
اخر|اخر|أ خ ر|فَاعِل|adjective|last|Last.|وَالْآخِرُ.|And the Last.|57:3
ظاهر|ظاهر|ظ ه ر|فَاعِل|adjective|Manifest|Outward; Manifest.|وَالظَّاهِرُ وَالْبَاطِنُ.|And the Manifest and the Hidden.|57:3
باطن|باطن|ب ط ن|فَاعِل|adjective|Hidden|Inward; Hidden.|وَالْبَاطِنُ.|And the Hidden.|57:3
قبل|قبل|ق ب ل|فَعْل|noun|before|Before.|مِنْ قَبْلُ.|Before.|2:25
بعد|بعد|ب ع د|فَعْل|noun|after|After.|مِنْ بَعْدِ.|After.|2:27
حين|حين|ح ي ن|فِعْل|noun|time|A time.|حِينَئِذٍ.|At that time.|56:84
وقت|وقت|و ق ت|فَعْل|noun|time|An appointed time.|إِنَّ الصَّلَاةَ كَانَتْ عَلَى الْمُؤْمِنِينَ كِتَابًا مَوْقُوتًا.|Prayer is prescribed for believers at appointed times.|4:103
اجل|اجل|أ ج ل|فَعَل|noun|term|A fixed term.|لِكُلِّ أَجَلٍ كِتَابٌ.|For every term is a decree.|13:38
ساعة_r|ساعة|س و ع|فَعَلَة|noun|hour|Hour. Practice.|يَسْأَلُونَكَ عَنِ السَّاعَةِ.|They ask you about the Hour.|7:187
ان|ان|—|—|particle|that; indeed|That; indeed (light form).|أَنْ تَقُولُوا.|Lest you say.|—|—|—|
ان_heavy|ان|—|—|particle|indeed|Indeed. Practice.|إِنَّ اللَّهَ مَعَنَا.|Indeed Allah is with us.|9:40
كان_r|كان|ك و ن|فَعَلَ|verb|was|Was. Practice.|كَانَ اللَّهُ غَفُورًا.|Allah is Forgiving.|4:96
ليس|ليس|ل ي س|فَعِلَ|verb|is not|Is not.|لَيْسَ كَمِثْلِهِ شَيْءٌ.|There is nothing like Him.|42:11
صار|صار|ص ي ر|فَعَلَ|verb|he became|To become.|ثُمَّ إِلَيْهِ تُرْجَعُونَ.|Then to Him you will be returned.|2:28
رجع|رجع|ر ج ع|فَعَلَ|verb|he returned|To return.|إِنَّا لِلَّهِ وَإِنَّا إِلَيْهِ رَاجِعُونَ.|Indeed we belong to Allah, and to Him we return.|2:156
رد|رد|ر د د|فَعَلَ|verb|he returned something|To send back.|فَرَدَدْنَاهُ إِلَىٰ أُمِّهِ.|So We returned him to his mother.|28:13
جاء|جاء|ج ي أ|فَعَلَ|verb|he came|To come.|جَاءَ الْحَقُّ.|The truth has come.|17:81
اتى|اتى|أ ت ي|فَعَلَ|verb|he came; brought|To come or bring.|آتَيْنَاكَ.|We gave you.|15:87
ذهب_v|ذهب|ذ ه ب|فَعَلَ|verb|he went|To go.|اذْهَبْ إِلَىٰ فِرْعَوْنَ.|Go to Pharaoh.|20:24
خرج|خرج|خ ر ج|فَعَلَ|verb|he went out|To go out.|اخْرُجْ مِنْهَا.|Get out of it.|7:13
دخل|دخل|د خ ل|فَعَلَ|verb|he entered|To enter.|ادْخُلُوا الْجَنَّةَ.|Enter Paradise.|7:49
نزل|نزل|ن ز ل|فَعَلَ|verb|he descended|To descend or come down.|نَزَلَ بِهِ الرُّوحُ الْأَمِينُ.|The Trustworthy Spirit brought it down.|26:193
انزل|انزل|ن ز ل|أَفْعَلَ|verb|he sent down|To send down.|إِنَّا أَنْزَلْنَاهُ فِي لَيْلَةِ الْقَدْرِ.|Indeed We sent it down on the Night of Decree.|97:1
رفع|رفع|ر ف ع|فَعَلَ|verb|he raised|To raise.|وَرَفَعْنَا فَوْقَكُمُ الطُّورَ.|And We raised the Mount above you.|2:63
وضع|وضع|و ض ع|فَعَلَ|verb|he placed|To place.|وَوَضَعْنَا عَنْكَ وِزْرَكَ.|And We removed from you your burden.|94:2
اخذ|اخذ|أ خ ذ|فَعَلَ|verb|he took|To take.|خُذِ الْكِتَابَ بِقُوَّةٍ.|Take the Book with strength.|19:12
اعطى|اعطى|ع ط و|أَفْعَلَ|verb|he gave|To give.|إِنَّا أَعْطَيْنَاكَ الْكَوْثَرَ.|Indeed We have given you abundance.|108:1
وهب_r|وهب|و ه ب|فَعَلَ|verb|he granted|To grant. Practice.|الْحَمْدُ لِلَّهِ الَّذِي وَهَبَ لِي.|Praise to Allah who granted me.|14:39
منع|منع|م ن ع|فَعَلَ|verb|he withheld|To withhold.|وَيَمْنَعُونَ الْمَاعُونَ.|And they withhold small kindnesses.|107:7
ماعون|ماعون|م ع ن|فَاعُول|noun|small kindness|Small acts of aid.|وَيَمْنَعُونَ الْمَاعُونَ.|And they withhold simple assistance.|107:7
سال|سال|س أ ل|فَعَلَ|verb|he asked|To ask.|يَسْأَلُونَكَ.|They ask you.|2:189
اجاب|اجاب|ج و ب|أَفْعَلَ|verb|he answered|To answer.|أُجِيبُ دَعْوَةَ الدَّاعِ.|I answer the call of the caller.|2:186
دعا|دعا|د ع و|فَعَلَ|verb|he called|To call or supplicate.|ادْعُونِي أَسْتَجِبْ لَكُمْ.|Call upon Me; I will answer you.|40:60
استجاب|استجاب|ج و ب|اسْتَفْعَلَ|verb|he responded|To respond.|فَاسْتَجَابَ لَهُمْ رَبُّهُمْ.|So their Lord responded to them.|3:195
نادى|نادى|ن د و|فَاعَلَ|verb|he called out|To call out.|إِذْ نَادَىٰ رَبَّهُ.|When he called his Lord.|19:3
صرخ|صرخ|ص ر خ|فَعَلَ|verb|he cried out|To cry out.|وَهُمْ يَصْطَرِخُونَ فِيهَا.|And they cry out therein.|35:37
بكى|بكى|ب ك ي|فَعَلَ|verb|he wept|To weep.|فَلْيَضْحَكُوا قَلِيلًا وَلْيَبْكُوا كَثِيرًا.|Let them laugh a little and weep much.|9:82
ضحك|ضحك|ض ح ك|فَعِلَ|verb|he laughed|To laugh.|فَضَحِكَتْ.|Then she laughed.|11:71
فرح|فرح|ف ر ح|فَعِلَ|verb|he rejoiced|To rejoice.|لَا تَفْرَحْ.|Do not rejoice (arrogantly).|28:76
حزن|حزن|ح ز ن|فَعِلَ|verb|he grieved|To grieve.|لَا تَحْزَنْ.|Do not grieve.|9:40
حزن_n|حزن|ح ز ن|فَعَل|noun|grief|Grief.|الْحَمْدُ لِلَّهِ الَّذِي أَذْهَبَ عَنَّا الْحَزَنَ.|Praise to Allah who removed grief from us.|35:34
خوف_v|خاف|خ و ف|فَعِلَ|verb|he feared|To fear. Practice.|فَلَا تَخَافُوهُمْ وَخَافُونِ.|Do not fear them; fear Me.|3:175
امن_safe|امن|أ م ن|فَعِلَ|verb|he was safe|To be safe.|أَفَأَمِنُوا مَكْرَ اللَّهِ.|Did they feel secure from Allah's plan?|7:99
طمأن|اطمأن|ط م أ ن|افْعَلَلَّ|verb|he was at rest|To be tranquil.|أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ.|Surely hearts find rest in the remembrance of Allah.|13:28
سكن|سكن|س ك ن|فَعَلَ|verb|he dwelt; calmed|To dwell or become still.|لِتَسْكُنُوا إِلَيْهَا.|That you may find rest in them.|30:21
سكن_n|سكن|س ك ن|فَعَل|noun|rest; dwelling|Rest or dwelling.|إِنَّ صَلَاتَكَ سَكَنٌ لَهُمْ.|Indeed your prayer is a comfort for them.|9:103
راحة|راحة|ر و ح|فَعَالَة|noun|rest|Rest. Related vocabulary.|—|—|—|
تعب|تعب|ت ع ب|فَعَل|noun|fatigue|Fatigue. Ethics of labor vocabulary.|—|—|—|
نوم|نوم|ن و م|فَعْل|noun|sleep|Sleep.|لَا تَأْخُذُهُ سِنَةٌ وَلَا نَوْمٌ.|Neither drowsiness nor sleep overtakes Him.|2:255
سنة|سنة|و س ن|فِعْلَة|noun|drowsiness|Drowsiness.|لَا تَأْخُذُهُ سِنَةٌ.|Drowsiness does not overtake Him.|2:255
يقظة|يقظة|ي ق ظ|فَعْلَة|noun|wakefulness|Wakefulness.|—|—|—|
حلم_dream|حلم|ح ل م|فُعْل|noun|dream|A dream.|أَضْغَاثُ أَحْلَامٍ.|Confused dreams.|12:44
رؤيا|رؤيا|ر أ ي|فُعْلَى|noun|vision; dream|A vision.|قَدْ صَدَّقْتَ الرُّؤْيَا.|You have fulfilled the vision.|37:105
وحي|وحي|و ح ي|فَعْل|noun|revelation|Revelation.|إِنْ هُوَ إِلَّا وَحْيٌ يُوحَىٰ.|It is nothing but revelation revealed.|53:4
اوحى|اوحى|و ح ي|أَفْعَلَ|verb|he revealed|To reveal or inspire.|وَأَوْحَىٰ رَبُّكَ.|And your Lord inspired.|16:68
الهام|الهام|ل ه م|إِفْعَال|noun|inspiration|Inspiration.|فَأَلْهَمَهَا فُجُورَهَا وَتَقْوَاهَا.|Then He inspired it with its wickedness and its taqwa.|91:8
الهم|الهم|ل ه م|أَفْعَلَ|verb|he inspired|To inspire.|فَأَلْهَمَهَا.|Then He inspired it.|91:8
فجور|فجور|ف ج ر|فُعُول|noun|wickedness|Wickedness.|فُجُورَهَا وَتَقْوَاهَا.|Its wickedness and its taqwa.|91:8
زكى|زكى|ز ك و|فَعَّلَ|verb|he purified|To purify.|قَدْ أَفْلَحَ مَنْ زَكَّاهَا.|He has succeeded who purifies it.|91:9
دسى|دسى|د س و|فَعَّلَ|verb|he buried; corrupted|To bury or corrupt the soul.|وَقَدْ خَابَ مَنْ دَسَّاهَا.|And he has failed who buries it.|91:10
خاب|خاب|خ ي ب|فَعَلَ|verb|he failed|To fail.|وَقَدْ خَابَ مَنِ افْتَرَىٰ.|He has failed who invents lies.|20:61
افترى|افترى|ف ر ي|افْتَعَلَ|verb|he invented a lie|To fabricate.|وَمَنْ أَظْلَمُ مِمَّنِ افْتَرَىٰ عَلَى اللَّهِ كَذِبًا.|Who is more unjust than one who invents a lie against Allah?|6:21
بهتان|بهتان|ب ه ت|فُعْلَان|noun|slander|A slanderous lie.|سُبْحَانَكَ هٰذَا بُهْتَانٌ عَظِيمٌ.|Glory to You; this is a great slander.|24:16
غيبة|غيبة|غ ي ب|فِعْلَة|noun|backbiting|Speaking about someone in their absence with what they dislike. Ethics term.|وَلَا يَغْتَبْ بَعْضُكُمْ بَعْضًا.|Do not backbite one another.|49:12
نميمة|نميمة|ن م م|فَعِيلَة|noun|talebearing|Carrying tales to cause harm.|هَمَّازٍ مَشَّاءٍ بِنَمِيمٍ.|A scorner, going about with malicious gossip.|68:11
همز|همز|ه م ز|فَعَلَ|verb|he slandered|To slander or poke fault.|وَيْلٌ لِكُلِّ هُمَزَةٍ لُمَزَةٍ.|Woe to every scorner and mocker.|104:1
لمز|لمز|ل م ز|فَعَلَ|verb|he mocked; defamed|To defame.|الَّذِينَ يَلْمِزُونَ الْمُطَّوِّعِينَ.|Those who criticize the contributors.|9:79
سخر|سخر|س خ ر|فَعِلَ|verb|he mocked|To mock.|لَا يَسْخَرْ قَوْمٌ مِنْ قَوْمٍ.|Let not a people mock another people.|49:11
استهزاء|استهزاء|ه ز أ|اسْتِفْعَال|noun|mockery|Mockery.|اللَّهُ يَسْتَهْزِئُ بِهِمْ.|Allah mocks them (in recompense).|2:15
هزأ|هزأ|ه ز أ|فَعِلَ|verb|he mocked|To ridicule.|أَبِاللَّهِ وَآيَاتِهِ وَرَسُولِهِ كُنْتُمْ تَسْتَهْزِئُونَ.|Was it Allah, His verses, and His Messenger that you mocked?|9:65
لقب|لقب|ل ق ب|فَعَل|noun|nickname|A nickname, often harmful.|وَلَا تَنَابَزُوا بِالْأَلْقَابِ.|Do not insult one another with nicknames.|49:11
ظن_سوء|ظن|ظ ن ن|فَعْل|noun|suspicion|Suspicion.|اجْتَنِبُوا كَثِيرًا مِنَ الظَّنِّ.|Avoid much suspicion.|49:12
تجسس|تجسس|ج س س|تَفَعُّل|noun|spying|Spying.|وَلَا تَجَسَّسُوا.|And do not spy.|49:12
عيب|عيب|ع ي ب|فَعْل|noun|fault|A fault.|فَأَرَدْتُ أَنْ أَعِيبَهَا.|I intended to damage it.|18:79
عورة|عورة|ع و ر|فَعْلَة|noun|privacy; nakedness|Privacy that should be covered.|ثَلَاثُ عَوْرَاتٍ لَكُمْ.|Three times of privacy for you.|24:58
سر|سر|س ر ر|فِعْل|noun|secret|A secret.|يَعْلَمُ السِّرَّ وَأَخْفَىٰ.|He knows the secret and what is more hidden.|20:7
جهر|جهر|ج ه ر|فَعَلَ|verb|he spoke openly|To speak openly.|سَوَاءٌ مِنْكُمْ مَنْ أَسَرَّ الْقَوْلَ وَمَنْ جَهَرَ بِهِ.|Equal among you is one who conceals speech and one who publishes it.|13:10
اسر|اسر|س ر ر|أَفْعَلَ|verb|he concealed speech|To keep speech secret.|وَأَسِرُّوا قَوْلَكُمْ أَوِ اجْهَرُوا بِهِ.|Conceal your speech or proclaim it.|67:13
علن|اعلن|ع ل ن|أَفْعَلَ|verb|he made public|To make public.|يَعْلَمُ مَا يُسِرُّونَ وَمَا يُعْلِنُونَ.|He knows what they conceal and what they proclaim.|2:77
خفي|خفي|خ ف ي|فَعِلَ|verb|it was hidden|To be hidden.|لَا يَخْفَىٰ عَلَى اللَّهِ مِنْهُمْ شَيْءٌ.|Nothing about them is hidden from Allah.|40:16
ظهر|ظهر|ظ ه ر|فَعَلَ|verb|it appeared|To appear.|ظَهَرَ الْفَسَادُ.|Corruption has appeared.|30:41
بطن|بطن|ب ط ن|فَعَلَ|verb|it was inward|To be inward.|مَا ظَهَرَ مِنْهَا وَمَا بَطَنَ.|What is apparent of them and what is hidden.|6:151
علن_n|علن|ع ل ن|فَعَل|noun|publicity|Openness.|سِرًّا وَعَلَانِيَةً.|Secretly and openly.|2:274
سر_r|سر|س ر ر|فِعْل|noun|secret|Secret. Practice.|يُنْفِقُونَ أَمْوَالَهُمْ بِاللَّيْلِ وَالنَّهَارِ سِرًّا وَعَلَانِيَةً.|They spend their wealth by night and day, secretly and openly.|2:274
ليل_r|ليل|ل ي ل|فَعْل|noun|night|Night. Practice.|بِاللَّيْلِ وَالنَّهَارِ.|By night and day.|2:274
نهار_r|نهار|ن ه ر|فَعَال|noun|daytime|Daytime. Practice.|وَالنَّهَارِ.|And the day.|92:2
اجر_سر|اجر|أ ج ر|فَعْل|noun|reward|Reward. Practice.|فَلَهُمْ أَجْرُهُمْ عِنْدَ رَبِّهِمْ.|They will have their reward with their Lord.|2:274
خوف_لا|خوف|خ و ف|فَعْل|noun|fear|Fear. Practice.|وَلَا خَوْفٌ عَلَيْهِمْ.|No fear will be upon them.|2:274
حزن_لا|حزن|ح ز ن|فَعَل|noun|grief|Grief. Practice.|وَلَا هُمْ يَحْزَنُونَ.|Nor will they grieve.|2:274
مسكين_r|مسكين|س ك ن|مِفْعِيل|noun|needy|Needy. Practice.|مِسْكِينًا وَيَتِيمًا وَأَسِيرًا.|The needy, the orphan, and the captive.|76:8
اسير_r|اسير|أ س ر|فَعِيل|noun|captive|Captive. Practice.|وَأَسِيرًا.|And the captive.|76:8
وجه_r|وجه|و ج ه|فَعْل|noun|face; sake|Face, or for the sake of.|إِنَّمَا نُطْعِمُكُمْ لِوَجْهِ اللَّهِ.|We feed you only for the sake of Allah.|76:9
شكر_لا|شكر|ش ك ر|فُعْل|noun|thanks|Thanks. Practice.|لَا نُرِيدُ مِنْكُمْ جَزَاءً وَلَا شُكُورًا.|We want from you neither reward nor thanks.|76:9
جزاء_لا|جزاء|ج ز ي|فَعَال|noun|reward|Reward. Practice.|لَا نُرِيدُ مِنْكُمْ جَزَاءً.|We do not want a reward from you.|76:9
قهر|قهر|ق ه ر|فَعَلَ|verb|he oppressed|To oppress or overpower.|فَأَمَّا الْيَتِيمَ فَلَا تَقْهَرْ.|As for the orphan, do not oppress him.|93:9
نهر|نهر|ن ه ر|فَعَلَ|verb|he repelled|To drive away harshly.|وَأَمَّا السَّائِلَ فَلَا تَنْهَرْ.|As for the petitioner, do not repel him.|93:10
حدث|حدث|ح د ث|فَعَّلَ|verb|he proclaimed|To speak of a blessing.|وَأَمَّا بِنِعْمَةِ رَبِّكَ فَحَدِّثْ.|As for the favor of your Lord, proclaim it.|93:11
دع|دع|د ع ع|فَعَلَ|verb|he pushed away|To shove away.|فَذٰلِكَ الَّذِي يَدُعُّ الْيَتِيمَ.|That is the one who pushes away the orphan.|107:2
حض|حض|ح ض ض|فَعَلَ|verb|he urged|To urge.|وَلَا يَحُضُّ عَلَىٰ طَعَامِ الْمِسْكِينِ.|And does not encourage feeding the needy.|107:3
ساهون|ساهون|س ه و|فَاعِل|adjective|heedless|Heedless.|الَّذِينَ هُمْ عَنْ صَلَاتِهِمْ سَاهُونَ.|Those who are heedless of their prayer.|107:5
راءون|راءون|ر أ ي|فَاعِل|adjective|showing off|Those who make a show.|الَّذِينَ هُمْ يُرَاءُونَ.|Those who make show of deeds.|107:6
كسب_طيب|كسب|ك س ب|فَعْل|noun|earnings|Earnings. Practice.|أَنْفِقُوا مِنْ طَيِّبَاتِ مَا كَسَبْتُمْ.|Spend from the good things you have earned.|2:267
طيبات|طيبات|ط ي ب|فَعِّلَات|noun|good things|Good things.|مِنْ طَيِّبَاتِ مَا كَسَبْتُمْ.|From the good things you earned.|2:267
اخرج|اخرج|خ ر ج|أَفْعَلَ|verb|he brought forth|To bring out.|وَمِمَّا أَخْرَجْنَا لَكُمْ مِنَ الْأَرْضِ.|And from what We brought forth for you from the earth.|2:267
تيمم_ردي|تيمم|ي م م|تَفَعَّلَ|verb|he aimed for|To head toward.|وَلَا تَيَمَّمُوا الْخَبِيثَ مِنْهُ تُنْفِقُونَ.|Do not aim toward the bad of it to spend.|2:267
غمض|اغمض|غ م ض|أَفْعَلَ|verb|he closed eyes|To close the eyes; to overlook grudgingly.|إِلَّا أَنْ تُغْمِضُوا فِيهِ.|Unless you close your eyes to it.|2:267
غني_حميد|غني|غ ن ي|فَعِيل|adjective|Self-sufficient|Free of need. Practice.|أَنَّ اللَّهَ غَنِيٌّ حَمِيدٌ.|That Allah is Free of need, Praiseworthy.|2:267
وسع|وسع|و س ع|فَعَلَ|verb|he encompassed|To encompass or be ample.|وَسِعَ كُرْسِيُّهُ السَّمَاوَاتِ وَالْأَرْضَ.|His Kursi extends over the heavens and the earth.|2:255
واسع|واسع|و س ع|فَاعِل|adjective|All-Encompassing|Vast; encompassing.|إِنَّ اللَّهَ وَاسِعٌ عَلِيمٌ.|Indeed Allah is All-Encompassing, Knowing.|2:247
سعة|سعة|و س ع|فِعْلَة|noun|capacity; amplitude|Capacity.|لِيُنْفِقْ ذُو سَعَةٍ مِنْ سَعَتِهِ.|Let a man of means spend from his means.|65:7
قدر|قدر|ق د ر|فَعَلَ|verb|he measured; decreed|To measure or decree.|وَمَنْ قُدِرَ عَلَيْهِ رِزْقُهُ.|And whoever has his provision restricted.|65:7
قدر_n|قدر|ق د ر|فَعَل|noun|measure; decree|Measure or decree.|إِنَّا كُلَّ شَيْءٍ خَلَقْنَاهُ بِقَدَرٍ.|Indeed We created everything according to a measure.|54:49
قدير|قدير|ق د ر|فَعِيل|adjective|Able|All-Able.|إِنَّ اللَّهَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ.|Indeed Allah is Able to do all things.|2:20
قدرة|قدرة|ق د ر|فُعْلَة|noun|power|Power.|—|—|—|
استطاعة|استطاعة|ط و ع|اسْتِفْعَالَة|noun|ability|Ability.|لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا.|Allah does not charge a soul except with what it can bear.|2:286
كلف|كلف|ك ل ف|فَعَّلَ|verb|he charged|To charge with a duty.|لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا.|Allah does not burden a soul beyond its capacity.|2:286
وسع_n|وسع|و س ع|فُعْل|noun|capacity|Capacity.|إِلَّا وُسْعَهَا.|Except its capacity.|2:286
نسي_r|نسي|ن س ي|فَعِلَ|verb|he forgot|To forget. Practice.|رَبَّنَا لَا تُؤَاخِذْنَا إِنْ نَسِينَا أَوْ أَخْطَأْنَا.|Our Lord, do not take us to task if we forget or err.|2:286
خطا|اخطأ|خ ط أ|أَفْعَلَ|verb|he erred|To make a mistake.|أَوْ أَخْطَأْنَا.|Or we err.|2:286
اصر|اصر|أ ص ر|فِعْل|noun|burden; covenant load|A heavy burden.|رَبَّنَا وَلَا تَحْمِلْ عَلَيْنَا إِصْرًا.|Our Lord, do not lay upon us a burden.|2:286
حمل|حمل|ح م ل|فَعَلَ|verb|he carried|To carry.|لَا تَحْمِلْ عَلَيْنَا إِصْرًا.|Do not lay a burden upon us.|2:286
طاقة|طاقة|ط و ق|فَعَالَة|noun|capacity to bear|What one can bear.|رَبَّنَا وَلَا تُحَمِّلْنَا مَا لَا طَاقَةَ لَنَا بِهِ.|Our Lord, do not burden us with what we cannot bear.|2:286
عفا_r|عفا|ع ف و|فَعَلَ|verb|he pardoned|To pardon. Practice.|وَاعْفُ عَنَّا.|And pardon us.|2:286
غفر_r|غفر|غ ف ر|فَعَلَ|verb|he forgave|To forgive. Practice.|وَاغْفِرْ لَنَا.|And forgive us.|2:286
رحم_r|رحم|ر ح م|فَعِلَ|verb|he had mercy|To have mercy. Practice.|وَارْحَمْنَا.|And have mercy on us.|2:286
مولى|مولى|و ل ي|مَفْعَل|noun|protector; master|Protector.|أَنْتَ مَوْلَانَا.|You are our Protector.|2:286
نصر_r|نصر|ن ص ر|فَعَلَ|verb|he helped|To help. Practice.|فَانْصُرْنَا عَلَى الْقَوْمِ الْكَافِرِينَ.|So help us against the denying people.|2:286
اتقوا|اتقى|و ق ي|افْتَعَلَ|verb|they were mindful|To be mindful of Allah.|يَا أَيُّهَا الَّذِينَ آمَنُوا اتَّقُوا اللَّهَ.|O you who believe, fear/be mindful of Allah.|59:18
نظر_نفس|نظر|ن ظ ر|فَعَلَ|verb|let him look|To look. Practice.|وَلْتَنْظُرْ نَفْسٌ مَا قَدَّمَتْ لِغَدٍ.|And let every soul look to what it has sent ahead for tomorrow.|59:18
قدم_v|قدم|ق د م|فَعَّلَ|verb|he sent ahead|To send forward.|مَا قَدَّمَتْ لِغَدٍ.|What it has sent ahead for tomorrow.|59:18
غد|غد|غ د و|فَعْل|noun|tomorrow|Tomorrow.|لِغَدٍ.|For tomorrow.|59:18
نسي_الله|نسي|ن س ي|فَعِلَ|verb|they forgot|To forget. Practice.|وَلَا تَكُونُوا كَالَّذِينَ نَسُوا اللَّهَ.|Do not be like those who forgot Allah.|59:19
انسى|انسى|ن س ي|أَفْعَلَ|verb|he made forget|To cause to forget.|فَأَنْسَاهُمْ أَنْفُسَهُمْ.|So He made them forget themselves.|59:19
فاسق|فاسق|ف س ق|فَاعِل|noun|rebellious sinner|One who defiantly disobeys.|أُولٰئِكَ هُمُ الْفَاسِقُونَ.|Those are the defiantly disobedient.|59:19
اصحاب_نار|اصحاب|ص ح ب|أَفْعَال|noun|companions|Companions; people of.|لَا يَسْتَوِي أَصْحَابُ النَّارِ وَأَصْحَابُ الْجَنَّةِ.|The companions of the Fire and the companions of Paradise are not equal.|59:20
فائز|فائز|ف و ز|فَاعِل|adjective|successful|Successful.|أَصْحَابُ الْجَنَّةِ هُمُ الْفَائِزُونَ.|The companions of Paradise are the successful.|59:20
بصيرة|بصيرة|ب ص ر|فَعِيلَة|noun|insight; witness|Clear insight; a witness against oneself.|بَلِ الْإِنْسَانُ عَلَىٰ نَفْسِهِ بَصِيرَةٌ.|Rather, man is a witness against himself.|75:14
معاذير|معاذير|ع ذ ر|مَفَاعِيل|noun|excuses|Excuses.|وَلَوْ أَلْقَىٰ مَعَاذِيرَهُ.|Even if he presents his excuses.|75:15
عذر|عذر|ع ذ ر|فُعْل|noun|excuse|An excuse.|عُذْرًا أَوْ نُذْرًا.|As excuse or warning.|77:6
نذر_warn|نذر|ن ذ ر|فُعْل|noun|warning|A warning.|عُذْرًا أَوْ نُذْرًا.|As excuse or warning.|77:6
انذر|انذر|ن ذ ر|أَفْعَلَ|verb|he warned|To warn.|إِنَّا أَنْذَرْنَاكُمْ عَذَابًا قَرِيبًا.|Indeed We have warned you of a near punishment.|78:40
بشير|بشير|ب ش ر|فَعِيل|noun|bringer of good news|A bearer of good news.|بَشِيرًا وَنَذِيرًا.|A bringer of good news and a warner.|2:119
نذير|نذير|ن ذ ر|فَعِيل|noun|warner|A warner.|إِنَّمَا أَنْتَ نَذِيرٌ.|You are only a warner.|11:12
بشر|بشر|ب ش ر|فَعَلَ|verb|he gave good news|To give glad tidings.|وَبَشِّرِ الَّذِينَ آمَنُوا.|And give good news to those who believe.|2:25
بشرى|بشرى|ب ش ر|فُعْلَى|noun|glad tidings|Good news.|لَهُمُ الْبُشْرَىٰ.|For them are glad tidings.|10:64
امنوا_r|امنوا|أ م ن|أَفْعَلُوا|verb|they believed|They believed. Practice.|إِلَّا الَّذِينَ آمَنُوا.|Except those who believe.|103:3
عملوا|عمل|ع م ل|فَعِلُوا|verb|they did|They did.|وَعَمِلُوا الصَّالِحَاتِ.|And they did righteous deeds.|103:3
صالحات|صالحات|ص ل ح|فَاعِلَات|noun|righteous deeds|Righteous deeds.|وَعَمِلُوا الصَّالِحَاتِ.|And they did righteous deeds.|103:3
تواصوا|تواصى|و ص ي|تَفَاعَلُوا|verb|they enjoined one another|They mutually enjoined.|وَتَوَاصَوْا بِالْحَقِّ.|And they enjoined one another to truth.|103:3
صبر_r|صبر|ص ب ر|فَعْل|noun|patience|Patience. Practice.|وَتَوَاصَوْا بِالصَّبْرِ.|And they enjoined one another to patience.|103:3
انسان_r|انسان|أ ن س|فِعْلَان|noun|human|Human. Practice.|إِنَّ الْإِنْسَانَ لَفِي خُسْرٍ.|Indeed man is in loss.|103:2
عصر_r|عصر|ع ص ر|فَعْل|noun|time|Time. Practice.|وَالْعَصْرِ.|By time.|103:1
الا_r|الا|—|—|particle|except|Except. Practice.|إِلَّا الَّذِينَ آمَنُوا.|Except those who believe.|103:3
الذين_103|الذين|—|—|pronoun|those who|Those who. Practice.|الَّذِينَ آمَنُوا.|Those who believe.|103:3
حق_103|حق|ح ق ق|فَعْل|noun|truth|Truth. Closing review.|وَتَوَاصَوْا بِالْحَقِّ.|And they enjoined truth.|103:3
صبر_103|صبر|ص ب ر|فَعْل|noun|patience|Patience. Closing review.|وَتَوَاصَوْا بِالصَّبْرِ.|And they enjoined patience.|103:3
عمل_103|عمل|ع م ل|فَعَل|noun|deed|Deed. Closing review.|وَعَمِلُوا الصَّالِحَاتِ.|And they did righteous deeds.|103:3
ايمان_103|ايمان|أ م ن|إِفْعَال|noun|faith|Faith. Closing review.|الَّذِينَ آمَنُوا.|Those who believe.|103:3
خسر_103|خسر|خ س ر|فُعْل|noun|loss|Loss. Closing review.|إِنَّ الْإِنْسَانَ لَفِي خُسْرٍ.|Indeed man is in loss.|103:2
تواصي|تواصي|و ص ي|تَفَاعُل|noun|mutual counsel|Mutual sincere counsel.|وَتَوَاصَوْا بِالْحَقِّ وَتَوَاصَوْا بِالصَّبْرِ.|They enjoined truth and patience.|103:3
'''
    rows = []
    seen = set()
    seen_bares = _existing_bares()
    for line in raw.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        while parts and parts[-1] == "":
            parts.pop()
        if len(parts) > 10:
            parts = parts[:10]
        if len(parts) != 10:
            raise RuntimeError(f"Bad vocab line ({len(parts)}): {line}")
        lemma_plain, imlaei, root, pattern, pos, gloss, meaning, example, exg, ref = parts
        # skip empty placeholder examples
        if example == "—":
            example = lemma_plain
            exg = gloss
        if ref == "—":
            ref = "curriculum"
        key = _bare(imlaei or lemma_plain)
        if not key or key in seen_bares:
            continue
        seen_bares.add(key)
        n = 1
        id_ = f"w_b_{imlaei}"
        while id_ in seen:
            n += 1
            id_ = f"w_b_{imlaei}_{n}"
        seen.add(id_)
        lemma = lemma_plain
        rows.append(_w(id_, lemma, imlaei, root, pattern, pos, "foundations", gloss, meaning, example, exg, ref, 200 + len(rows), "production" if len(rows) % 7 == 0 else "recognition"))
    if len(rows) < 800:
        _fill_unique_quran_words(rows, seen, 800)
    return rows[:800]
