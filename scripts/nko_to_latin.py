#!/usr/bin/env python3
"""
nko_to_latin.py — Transcodeur déterministe N'Ko Unicode (U+07C0–U+07FF)
vers le bamanankan latin tonalisé (Profil C — CBR / Bamadaba, Unicode NFC).

Conventions linguistiques et orthographiques implémentées :
1. Voyelles exactes (attention : ߏ ≠ ߐ) :
   - ߊ (U+07CA) -> a    | ߋ (U+07CB) -> e    | ߌ (U+07CC) -> i
   - ߍ (U+07CD) -> ɛ    | ߎ (U+07CE) -> u    | ߏ (U+07CF) -> o
   - ߐ (U+07D0) -> ɔ
   - Voyelles modifiées par double point suscrit (U+07F3, emprunts ex. ߎ߳)
     ramenées au système à 7 voyelles du bamanankan (u, e, ɛ).

2. Consonnes standard & woloso :
   - ߒ (U+07D2) -> n (nasale syllabique porteuse de ton : ń, ǹ, ...)
   - ߓ b, ߔ p, ߕ t, ߖ j, ߗ c, ߘ d, ߙ r, ߚ rr, ߛ s, ߝ f, ߞ k, ߟ l,
     ߡ m, ߢ ɲ, ߣ n, ߤ h, ߥ w, ߦ y
   - ߠ (U+07E0, NA WOLOSO) -> n (allophone nasalisé de ߟ/l, ex. ߠߎ߬ -> nù, ߘߏ߲߬ߠߌ߲ -> dònnin)
   - ߧ (U+07E7, NYA WOLOSO) -> ɲ (allophone nasalisé de ߦ/y, ex. ߝߊ߬ߣߌ߲߬ߧߊ -> fàninɲa)
   - ߜ (U+07DC, GBA) :
     * Par défaut (`gba_mode="g"`), transcodé `g` conformément au bamanankan standard
       (Bamadaba ne contient aucune entrée en `gb` : /gb/ pan-mandingue est passé à `g`
       en bambara, ex. ߜߍߟߍ߲ -> gɛ́lɛn, ߜߎ߲߬ߘߎ -> gùndu, ߜߋߟߋ߲ߜߋߟߋ߲ -> gélengelen).
     * Avec `gba_mode="gb"` (`--gba gb`), transcodé `gb` (mode pan-mandingue/maninka)
       pour préserver la distinction réversible avec ߜ߭ (`g`).

3. Consonnes étrangères avec diacritique (U+07ED sur consonne) & dagbasinna :
   - ߜ߭ -> g (ߜ߭߭ -> gh), ߛ߭ -> sh, ߖ߭ -> z, ߝ߭ -> v, ߗ߭ -> zh, ߞ߭ -> kh,
     ߘ߭ -> dh, ߕ߭ -> th, ߓ߭ -> bh, ߔ߭ -> p, ߙ߭ -> r
   - ߑ (U+07D1, DAGBASINNA) : bloque la restitution vocalique dans les groupes
     consonantiques d'emprunts (ex. ߔߊߦߑߕߐ߲ -> páytɔn, ߘߋߟߑߕߊ -> délta).

4. Élision vocalique N'Ko (kankaraban, C1 C2 V sans ߑ) :
   - Quand deux consonnes N'Ko se suivent sans ߑ (ex. ߕߟߋ߬ߓߊ߮, ߜߟߍ߬ߦߊ, ߞߣߐ),
     la voyelle élidée après C1 reprend le timbre de la voyelle de C2
     (`tèlebâa`, `gɛ̀lɛya`, `kɔ́nɔ`). Si V est un ton bref bas/montant (U+07EC/U+07ED),
     le ton est reporté sur la première syllabe du pied (`tèle`, pas `tèlè`).

5. Tons, longueurs & nasalisation (U+07EB–U+07F5) -> Profil C (NFC) :
   - Voyelle sans diacritique : ton haut bref en 1re syllabe (`á`), neutre/non
     répété sur les syllabes suivantes en mode Profil C (`báara`, `sɛ̀nɛ`, `mòso`,
     `kɛ́ndɛya`, `ńko`). (`profil_c=False` marque chaque voyelle non diacritiquée d'un aigu.)
   - U+07EB (short high)       -> aigu (á, ɛ́, ...)
   - U+07EC (short low)        -> grave (à, ɛ̀, ...)
   - U+07ED (short rising)     -> caron (ǎ, ɛ̌, ...)
   - U+07EE (long descending)  -> voyelle doublée + circonflexe (âa, ɛ̂ɛ, ...)
   - U+07EF (long high)        -> voyelle doublée + aigu (áa, ɛ́ɛ, ...)
   - U+07F0 (long low)         -> voyelle doublée + grave (àa, ɛ̀ɛ, ...)
   - U+07F1 (long rising)      -> voyelle doublée + caron (ǎa, ɛ̌ɛ, ...)
   - U+07F2 (nasalisation)     -> `n` après la voyelle (ex. ߞߍ߲ -> kɛ́n, ߛߊ߲߭ -> sǎn)
   - U+07F4 / U+07F5           -> apostrophe droite `'`
   - Sortie strictement normalisée Unicode **NFC** (précomposés á/à/é/è/í/ì/ó/ò/ú/ù/ń/ǹ,
     combinants pour ɛ́/ɛ̀/ɛ̂/ɛ̌/ɔ́/ɔ̀/ɔ̂/ɔ̌).

Usage :
  python3 nko_to_latin.py "ߕߟߋ߬ߓߊ߮"
  python3 nko_to_latin.py --gba gb "ߜߎ߲߬ߘߎ"
  python3 nko_to_latin.py --test
"""

from __future__ import annotations

import argparse
import sys
import unicodedata

NKO_VOWELS: dict[str, str] = {
    "\u07ca": "a",
    "\u07cb": "e",
    "\u07cc": "i",
    "\u07cd": "ɛ",
    "\u07ce": "u",
    "\u07cf": "o",
    "\u07d0": "ɔ",
}

NKO_CONSONANTS_BASE: dict[str, str] = {
    "\u07d3": "b",
    "\u07d4": "p",
    "\u07d5": "t",
    "\u07d6": "j",
    "\u07d7": "c",
    "\u07d8": "d",
    "\u07d9": "r",
    "\u07da": "rr",
    "\u07db": "s",
    "\u07dc": "g",  # surchargé par gba_mode
    "\u07dd": "f",
    "\u07de": "k",
    "\u07df": "l",
    "\u07e0": "n",  # NA WOLOSO (allophone nasalisé de l)
    "\u07e1": "m",
    "\u07e2": "ɲ",
    "\u07e3": "n",
    "\u07e4": "h",
    "\u07e5": "w",
    "\u07e6": "y",
    "\u07e7": "ɲ",  # NYA WOLOSO (allophone nasalisé de y)
}

FOREIGN_CONSONANTS: dict[tuple[str, int], str] = {
    ("\u07dc", 1): "g",
    ("\u07dc", 2): "gh",
    ("\u07db", 1): "sh",
    ("\u07db", 2): "sh",
    ("\u07d6", 1): "z",
    ("\u07dd", 1): "v",
    ("\u07d7", 1): "zh",
    ("\u07de", 1): "kh",
    ("\u07d8", 1): "dh",
    ("\u07d5", 1): "th",
    ("\u07d3", 1): "bh",
    ("\u07d4", 1): "p",
    ("\u07d9", 1): "r",
}

TONE_HIGH_SHORT = "\u07eb"
TONE_LOW_SHORT = "\u07ec"
TONE_RISING_SHORT = "\u07ed"
TONE_DESC_LONG = "\u07ee"
TONE_HIGH_LONG = "\u07ef"
TONE_LOW_LONG = "\u07f0"
TONE_RISING_LONG = "\u07f1"

ALL_NKO_TONE_DIACRITICS = {
    TONE_HIGH_SHORT,
    TONE_LOW_SHORT,
    TONE_RISING_SHORT,
    TONE_DESC_LONG,
    TONE_HIGH_LONG,
    TONE_LOW_LONG,
    TONE_RISING_LONG,
}

NASAL_MARK = "\u07f2"
DOUBLE_DOT = "\u07f3"
DAGBASINNA = "\u07d1"
SYLLABIC_N = "\u07d2"
APOSTROPHES = {"\u07f4", "\u07f5"}
LAJANYALAN = "\u07fa"

NKO_PUNCT_MAP: dict[str, str] = {
    "\u07f8": ",",
    "\u07f9": "!",
    "\u07f7": ".",
    "\u060c": ",",
    "\u061b": ";",
    "\u061f": "?",
}

LATIN_TONAL_DIACRITICS = {"\u0300", "\u0301", "\u0302", "\u030c"}

INVISIBLE_CTRL = {
    "\ufeff", "\u200b", "\u200c", "\u200d", "\u200e", "\u200f",
    "\u202a", "\u202b", "\u202c", "\u202d", "\u202e",
    "\u2066", "\u2067", "\u2068", "\u2069",
}


def normalize_nfc(text: str) -> str:
    """Normalise une chaîne en Unicode NFC."""
    return unicodedata.normalize("NFC", text)


def detone_latin(text: str) -> str:
    """Supprime les diacritiques tonals latins en conservant ɛ, ɔ, ɲ, ŋ."""
    nfd = unicodedata.normalize("NFD", text)
    stripped = "".join(ch for ch in nfd if ch not in LATIN_TONAL_DIACRITICS)
    return unicodedata.normalize("NFC", stripped)


def contains_nko(text: str) -> bool:
    """Indique si la chaîne contient au moins un caractère N'Ko (U+07C0..U+07FF)."""
    return any("\u07c0" <= ch <= "\u07ff" for ch in text)


def _apply_vowel_tone(vowel: str, tone: str | None, mark_unmarked: bool) -> str:
    """Applique un ton N'Ko à une voyelle latine (retourne NFD combinable)."""
    if tone is None:
        return (vowel + "\u0301") if mark_unmarked else vowel
    if tone == TONE_HIGH_SHORT:
        return vowel + "\u0301"
    if tone == TONE_LOW_SHORT:
        return vowel + "\u0300"
    if tone == TONE_RISING_SHORT:
        return vowel + "\u030c"
    if tone == TONE_DESC_LONG:
        return vowel + "\u0302" + vowel
    if tone == TONE_HIGH_LONG:
        return vowel + "\u0301" + vowel
    if tone == TONE_LOW_LONG:
        return vowel + "\u0300" + vowel
    if tone == TONE_RISING_LONG:
        return vowel + "\u030c" + vowel
    return vowel


def _apply_syllabic_n_tone(tone: str | None, mark_unmarked: bool) -> str:
    """Applique un ton N'Ko à la nasale syllabique ߒ (U+07D2)."""
    if tone is None:
        return "n\u0301" if mark_unmarked else "n"
    if tone == TONE_HIGH_SHORT:
        return "n\u0301"
    if tone == TONE_LOW_SHORT:
        return "n\u0300"
    if tone == TONE_RISING_SHORT:
        return "n\u030c"
    if tone == TONE_DESC_LONG:
        return "n\u0302n"
    if tone == TONE_HIGH_LONG:
        return "n\u0301n"
    if tone == TONE_LOW_LONG:
        return "n\u0300n"
    if tone == TONE_RISING_LONG:
        return "n\u030cn"
    return "n"


def _tokenize_nko_items(text: str) -> list[tuple[str, list[str]]]:
    """Découpe le texte NFD en paires (caractère de base, marques combinantes Mn)."""
    nfd = unicodedata.normalize("NFD", text)
    items: list[tuple[str, list[str]]] = []
    i = 0
    n = len(nfd)
    while i < n:
        ch = nfd[i]
        if ch in INVISIBLE_CTRL:
            i += 1
            continue
        if unicodedata.category(ch) == "Mn":
            i += 1
            continue
        j = i + 1
        marks: list[str] = []
        while j < n and unicodedata.category(nfd[j]) == "Mn":
            marks.append(nfd[j])
            j += 1
        items.append((ch, marks))
        i = j
    return items


def nko_to_latin(
    text: str,
    *,
    gba_mode: str = "g",
    profil_c: bool = True,
) -> str:
    """
    Convertit une chaîne N'Ko Unicode en bamanankan latin tonalisé (NFC).

    Paramètres :
    - gba_mode : `"g"` (défaut, bamanankan standard) ou `"gb"` (pan-mandingue / maninka).
    - profil_c : `True` (défaut) applique la convention Profil C (1re syllabe toujours
      marquée, voyelles hautes non diacritiquées suivantes sans accent aigu redondant).
      `False` ajoute un accent aigu sur toute voyelle non diacritiquée.
    """
    if not text:
        return ""
    if gba_mode not in ("g", "gb"):
        raise ValueError(f"gba_mode invalide : {gba_mode!r} (attendu 'g' ou 'gb')")

    items = _tokenize_nko_items(text)
    out: list[str] = []
    syl_idx = 0
    skip_next_short_tone = False
    n = len(items)
    idx = 0

    while idx < n:
        ch, marks = items[idx]

        if ch in (DAGBASINNA, LAJANYALAN):
            idx += 1
            continue

        if ch in APOSTROPHES:
            out.append("'")
            syl_idx = 0
            skip_next_short_tone = False
            idx += 1
            continue

        if "\u07c0" <= ch <= "\u07c9":
            out.append(str(ord(ch) - 0x07C0))
            syl_idx = 0
            skip_next_short_tone = False
            idx += 1
            continue

        if ch in NKO_PUNCT_MAP:
            out.append(NKO_PUNCT_MAP[ch])
            syl_idx = 0
            skip_next_short_tone = False
            idx += 1
            continue

        if ch == SYLLABIC_N:
            tone = next((m for m in marks if m in ALL_NKO_TONE_DIACRITICS), None)
            mark_unmarked = (syl_idx == 0) or (not profil_c)
            out.append(_apply_syllabic_n_tone(tone, mark_unmarked))
            syl_idx += 1
            skip_next_short_tone = False
            idx += 1
            continue

        if ch in NKO_VOWELS:
            v = NKO_VOWELS[ch]
            tone = next((m for m in marks if m in ALL_NKO_TONE_DIACRITICS), None)
            if skip_next_short_tone and tone in (TONE_LOW_SHORT, TONE_RISING_SHORT):
                tone = None
            skip_next_short_tone = False
            nasal = NASAL_MARK in marks
            mark_unmarked = (syl_idx == 0) or (not profil_c)
            rendered = _apply_vowel_tone(v, tone, mark_unmarked)
            if nasal:
                rendered += "n"
            out.append(rendered)
            syl_idx += 1
            idx += 1
            continue

        if ch in NKO_CONSONANTS_BASE:
            ed_count = sum(1 for m in marks if m == TONE_RISING_SHORT)
            if ed_count > 0:
                cons = FOREIGN_CONSONANTS.get(
                    (ch, ed_count),
                    FOREIGN_CONSONANTS.get((ch, 1), NKO_CONSONANTS_BASE[ch]),
                )
            elif ch == "\u07dc":
                cons = gba_mode
            else:
                cons = NKO_CONSONANTS_BASE[ch]
            out.append(cons)

            # Élision vocalique (kankaraban) : C1 suivi d'une autre consonne N'Ko sans ߑ
            if idx + 1 < n and items[idx + 1][0] in NKO_CONSONANTS_BASE:
                k = idx + 1
                crossed_apostrophe = False
                found_v: str | None = None
                found_marks: list[str] = []
                while k < n and k <= idx + 4:
                    k_ch, k_m = items[k]
                    if k_ch in NKO_VOWELS:
                        found_v = NKO_VOWELS[k_ch]
                        found_marks = k_m
                        break
                    if k_ch in NKO_CONSONANTS_BASE:
                        k += 1
                    elif k_ch in APOSTROPHES:
                        crossed_apostrophe = True
                        k += 1
                    else:
                        break

                if found_v is not None:
                    c1_tone = next(
                        (m for m in marks if m in ALL_NKO_TONE_DIACRITICS and m != TONE_RISING_SHORT),
                        None,
                    )
                    if c1_tone is not None:
                        v_tone = c1_tone
                    elif not crossed_apostrophe:
                        next_tone = next(
                            (m for m in found_marks if m in ALL_NKO_TONE_DIACRITICS),
                            None,
                        )
                        if next_tone == TONE_LOW_SHORT:
                            v_tone = TONE_LOW_SHORT
                            skip_next_short_tone = True
                        elif next_tone == TONE_RISING_SHORT:
                            v_tone = TONE_RISING_SHORT
                            skip_next_short_tone = True
                        elif next_tone == TONE_LOW_LONG:
                            v_tone = TONE_LOW_SHORT
                        elif next_tone == TONE_RISING_LONG:
                            v_tone = TONE_RISING_SHORT
                        else:
                            v_tone = None
                    else:
                        v_tone = None

                    mark_unmarked = (syl_idx == 0) or (not profil_c)
                    out.append(_apply_vowel_tone(found_v, v_tone, mark_unmarked))
                    syl_idx += 1

            idx += 1
            continue

        # Caractères latins, espaces, ponctuation standard, chiffres, etc.
        out.append(ch)
        if not ch.isalpha():
            syl_idx = 0
            skip_next_short_tone = False
        idx += 1

    return normalize_nfc("".join(out))


# ---------------------------------------------------------------------------
# Suite de tests intégrée (--test)
# ---------------------------------------------------------------------------

TEST_CASES: list[tuple[str, str, str]] = [
    ("ߓߊ߯ߙߊ", "báara", "travail (voyelle longue haute + 2e syllabe non marquée)"),
    ("ߕߟߋ߬ߓߊ߮", "tèlebâa", "ordinateur (kankaraban e + ton bas + longue descendante)"),
    ("ߖߊ߬ߥߏ߬ߘߊ", "jàwòda", "entreprise commerciale (tons bas explicites)"),
    ("ߛߍ߬ߣߍ", "sɛ̀nɛ", "agriculture/culture (ɛ ouvert + ton bas)"),
    ("ߞߍ߲ߘߍߦߊ", "kɛ́ndɛya", "santé/tendreté (nasalisation + haut défaut 1re syl)"),
    ("ߡߏ߬ߛߏ", "mòso", "femme (voyelle ߏ = o fermé, ≠ ɔ)"),
    ("ߓߍ߫", "bɛ́", "copule/auxiliaire affirmatif (ɛ́ combinant NFC)"),
    ("ߕߍ߫", "tɛ́", "copule/auxiliaire négatif"),
    ("ߒߞߏ", "ńko", "N'Ko (nasale syllabique ߒ + ߞߏ)"),
    ("ߞߐߓߊ߮", "kɔ́bâa", "absent (voyelle ߐ = ɔ ouvert, ≠ o)"),
    ("ߞߵߊ߲ ߓߍ߲߬", "k'án bɛ̀n", "apostrophe tonale d'élision + nasalisation"),
    ("ߝߋ߲ ߠߎ߬", "fén nù", "NA WOLOSO ߠ -> n (pluriel après nasale)"),
    ("ߘߏ߲߬ߠߌ߲", "dònnin", "entrée/accès (ߠ -> n intervocalique)"),
    ("ߝߊ߬ߣߌ߲߬ߧߊ߬ߟߌ", "fànìnɲàli", "NYA WOLOSO ߧ -> ɲ"),
    ("ߜߎ߲߬ߘߎ", "gùndu", "secret (ߜ -> g en bamanankan)"),
    ("ߜ߭ߎߜ߭ߑߟߎ", "gúglu", "Google (ߜ߭ = g étranger + dagbasinna ߑ)"),
    ("ߛ߭ߟߌ߫", "shílí", "Chili (ߛ߭ = sh étranger)"),
    ("ߊߟߌߖ߭ߋߙߌߞߊ", "álizerika", "algérien (ߖ߭ = z étranger)"),
    ("ߝ߭ߊߘߎߖ߭", "váduz", "Vaduz (ߝ߭ = v, ߖ߭ = z)"),
    ("ߛߊ߲߭", "sǎn", "année (ton bref montant U+07ED sur voyelle -> caron)"),
    ("ߓߐ߱", "bɔ̌ɔ", "argile (ton long montant U+07F1 -> voyelle doublée + caron)"),
    ("ߡߊߖߌ߰", "májìi", "abaisser (ton long bas U+07F0 -> voyelle doublée + grave)"),
    ("ߔߊߦߑߕߐ߲", "páytɔn", "Python (dagbasinna ߑ bloque l'épenthèse)"),
    ("߁߉߉߆߸ ߞߊ߲!", "1996, kán!", "chiffres N'Ko et virgule U+07F8"),
]


def run_tests() -> int:
    """Exécute la suite de tests unitaires et affiche le bilan."""
    failures = 0
    for idx, (src, expected, desc) in enumerate(TEST_CASES, start=1):
        got = nko_to_latin(src)
        is_nfc = got == unicodedata.normalize("NFC", got)
        ok = (got == expected) and is_nfc
        status = "PASS" if ok else "FAIL"
        if not ok:
            failures += 1
        print(f"[{status}] #{idx:02d} {src:<18} -> {got:<18} (attendu: {expected:<18}) | {desc}")
        if not is_nfc:
            print(f"       ERREUR NFC : non normalisé ({got!r})")

    # Vérifications supplémentaires : NFC précomposé, mode gb, mode strict
    extra_checks = [
        (
            "NFC précomposé pour á/à/é/è/í/ì/ó/ò/ú/ù/ń",
            all(len(nko_to_latin(nko_ch)) == 1 for nko_ch in ("ߊ߫", "ߊ߬", "ߋ߫", "ߋ߬", "ߌ߫", "ߌ߬", "ߏ߫", "ߏ߬", "ߎ߫", "ߎ߬", "ߒ")),
        ),
        (
            "NFC combinant pour ɛ́/ɛ̀/ɔ́/ɔ̀",
            nko_to_latin("ߍ߫") == "ɛ\u0301" and nko_to_latin("ߐ߬") == "ɔ\u0300",
        ),
        (
            "Mode pan-mandingue --gba gb (ߜ -> gb, ߜ߭ -> g)",
            nko_to_latin("ߜߎ߲߬ߘߎ", gba_mode="gb") == "gbùndu"
            and nko_to_latin("ߜ߭ߎߜ߭ߑߟߎ", gba_mode="gb") == "gúglu",
        ),
        (
            "Mode syllabique strict profil_c=False",
            nko_to_latin("ߓߊ߯ߙߊ", profil_c=False) == "báará"
            and nko_to_latin("ߡߏ߬ߛߏ", profil_c=False) == "mòsó",
        ),
        (
            "detone_latin préserve ɛ, ɔ, ɲ",
            detone_latin(nko_to_latin("ߛߍ߬ߣߍ ߞߍ߲ߘߍߦߊ ߡߏ߬ߛߏ ߢߐ߲߰")) == "sɛnɛ kɛndɛya moso ɲɔɔn",
        ),
    ]
    for label, cond in extra_checks:
        status = "PASS" if cond else "FAIL"
        if not cond:
            failures += 1
        print(f"[{status}] EXTRA: {label}")

    total = len(TEST_CASES) + len(extra_checks)
    passed = total - failures
    print(f"\nRésultat tests nko_to_latin.py : {passed}/{total} réussis.")
    return 0 if failures == 0 else 1


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Transcodeur N'Ko Unicode -> Bambara latin tonal (Profil C NFC)"
    )
    parser.add_argument("text", nargs="?", help="Texte N'Ko à transcoder")
    parser.add_argument(
        "--gba",
        choices=("g", "gb"),
        default="g",
        help="Rendu de ߜ (U+07DC) : 'g' (bambara standard, défaut) ou 'gb' (maninka/pan-mandingue)",
    )
    parser.add_argument(
        "--strict-syllable-tones",
        action="store_true",
        help="Ajoute un accent aigu sur chaque voyelle non diacritiquée (désactive l'allègement Profil C)",
    )
    parser.add_argument("--test", action="store_true", help="Exécute la suite de tests intégrée")
    args = parser.parse_args()

    if args.test:
        sys.exit(run_tests())

    if args.text is not None:
        print(nko_to_latin(args.text, gba_mode=args.gba, profil_c=not args.strict_syllable_tones))
    else:
        data = sys.stdin.read()
        print(nko_to_latin(data, gba_mode=args.gba, profil_c=not args.strict_syllable_tones), end="")


if __name__ == "__main__":
    main()
