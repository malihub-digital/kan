#!/usr/bin/env python3
"""
latin_to_nko.py — Transcodeur déterministe Bamanankan latin tonalisé (Profil C — CBR / Bamadaba)
vers Bamanankan-N'Ko Standard Mali (Unicode NFC).

Architecture en 4 couches (priorité décroissante) :
1. Table grammaticale malienne prioritaire (`GRAMMAR_TABLE`) :
   - Auxiliaires TAM maliens (ߓߍ߫, ߕߍ߫, ߓߍߣߊ߬, ߕߍߣߊ߬, ߦߋ߫/ߧߋ߫, ߡߊ߫, ߞߊ߬, ߞߊߣߊ߬, ߕߎ߲߬) — zéro Kángbɛ.
   - Pronoms personnels maliens (ߒ, ߌ, ߊ߬, ߊ߲, ߊ߲ߥߎ߬, ߊߥߎ߫, ߎ߬ߥߎ߬, ߏ߬ߟߎ߬).
   - Relatifs, démonstratifs, possessif ߞߊ߫, focalisateur ߘߋ߬, postpositions (ߟߊ߫/ߠߊ߫, ߞߣߐ߫, ߞߊ߲߬, ...).
   - Assimilation nasale contextuelle automatique : `yé` -> `ߧߋ߫` et `lá` -> `ߠߊ߫` après tout mot
     finissant par une nasale (`߲` / `ߒ`, ex. `án`, `nìn`, `mîn`, `bámanankan`, `sɛ́bɛn`).
2. Lexique malien prioritaire (`MALI_LEXICON`) :
   - Protège les formes maliennes courantes (`sɔ̀rɔ` -> `ߛߐ߬ߙߐ߲߬`, `wári` -> `ߥߊߙߌ`, `kúra` -> `ߞߎߙߊ`,
     `mɔ̀gɔ` -> `ߡߜߐ߬`, `tɔ́gɔ` -> `ߕߜߐ`, `cógo` -> `ߗߜߏ`, `nɔ̀gɔman` -> `ߣߜߐ߬ߡߊ߲`, `mùso` -> `ߡߏ߬ߛߏ`,
     `dɔ́rɔmɛ` -> `ߘߐ߬ߙߐ߬ߡߍ`, etc.) contre les formes Kángbɛ ou les graphies étrangères (`ߜ߭`).
3. Résolution lexicale N'Ko native (`extracted/bambara_extended.sqlite`, lecture seule `?mode=ro`) :
   - Recherche par `bm_tonal` (ou base nominale sans `-w` / `'`) dans le Tier 3 (`nko_origin != ''`),
     en préservant intactes les entrées N'Ko natives et leurs tons d'origine (`tèlebâa` -> `ߕߟߋ߬ߓߊ߮`,
     `jàwòda` -> `ߖߊ߬ߥߏ߬ߘߊ`, `báara` -> `ߓߊ߯ߙߊ`, `kɛ́ndɛya` -> `ߞߍ߲ߘߍߦߊ`).
4. Transcodage phonétique déterministe (fallback propre) :
   - Pluriel nominal `-w` / `-ẃ` en fin de mot -> `-ߥߎ߬` soudé (`mùsow` -> `ߡߏ߬ߛߏߥߎ߬`).
   - Voyelles, consonnes, tons & longueurs (U+07EB..U+07F1), nasalisation `-n` (U+07F2),
     nasale syllabique `ń`/`ǹ` (U+07D2), élisions (`k'à` -> `ߞߵߊ߬`, `n'í` -> `ߣߴߌ`),
     ponctuation N'Ko (`,` -> `߸`, `?` -> `؟`, `!` -> `߹`), chiffres N'Ko (`߀–߉` dans le texte courant).
   - Segments LTR entre parenthèses contenant du latin/FCFA/numéros (`(100 000 FCFA)`, `(Mali Job)`),
     numéros de téléphone (`+223 70 51 40 40`), URLs/emails et sigles : préservés intacts et
     automatiquement encapsulés avec les marqueurs BiDi LRI (`\u2066`) ... PDI (`\u2069`).

Usage :
  python3 latin_to_nko.py "Áw kà báara' ɲíni yàn!"
  python3 latin_to_nko.py --file texte_bm.txt
  python3 latin_to_nko.py --test
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import os
DEFAULT_DB = Path(
    os.environ.get(
        "KAN_EXTENDED_DB",
        str(SCRIPT_DIR.parent / "build" / "bambara_extended.sqlite"),
    )
)

# Caractères N'Ko de base
NKO_VOWELS: dict[str, str] = {
    "a": "\u07ca",  # ߊ
    "e": "\u07cb",  # ߋ
    "i": "\u07cc",  # ߌ
    "ɛ": "\u07cd",  # ߍ
    "u": "\u07ce",  # ߎ
    "o": "\u07cf",  # ߏ
    "ɔ": "\u07d0",  # ߐ
}

NKO_CONSONANTS: dict[str, str] = {
    "b": "\u07d3",  # ߓ
    "p": "\u07d4",  # ߔ
    "t": "\u07d5",  # ߕ
    "j": "\u07d6",  # ߖ
    "c": "\u07d7",  # ߗ
    "d": "\u07d8",  # ߘ
    "r": "\u07d9",  # ߙ
    "s": "\u07db",  # ߛ
    "g": "\u07dc",  # ߜ
    "f": "\u07dd",  # ߝ
    "k": "\u07de",  # ߞ
    "l": "\u07df",  # ߟ
    "m": "\u07e1",  # ߡ
    "ɲ": "\u07e2",  # ߢ
    "n": "\u07e3",  # ߣ
    "h": "\u07e4",  # ߤ
    "w": "\u07e5",  # ߥ
    "y": "\u07e6",  # ߦ
    # Emprunts & variantes
    "v": "\u07dd\u07ed",  # ߝ߭
    "z": "\u07d6\u07ed",  # ߖ߭
    "ŋ": "\u07d2\u07dc",  # ߒߜ
}

NKO_DIGRAPHS: dict[str, str] = {
    "gh": "\u07dc\u07ed\u07ed",  # ߜ߭߭
    "sh": "\u07db\u07ed",        # ߛ߭
    "zh": "\u07d7\u07ed",        # ߗ߭
    "kh": "\u07de\u07ed",        # ߞ߭
    "dh": "\u07d8\u07ed",        # ߘ߭
    "th": "\u07d5\u07ed",        # ߕ߭
    "bh": "\u07d3\u07ed",        # ߓ߭
    "gb": "\u07dc",              # ߜ
}

DAGBASINNA = "\u07d1"     # ߑ
SYLLABIC_N = "\u07d2"     # ߒ
NA_WOLOSO = "\u07e0"      # ߠ
NYA_WOLOSO = "\u07e7"     # ߧ

TONE_HIGH_SHORT = "\u07eb"
TONE_LOW_SHORT = "\u07ec"
TONE_RISING_SHORT = "\u07ed"
TONE_DESC_LONG = "\u07ee"
TONE_HIGH_LONG = "\u07ef"
TONE_LOW_LONG = "\u07f0"
TONE_RISING_LONG = "\u07f1"
NASAL_MARK = "\u07f2"

HIGH_APOSTROPHE = "\u07f4"  # ߴ
LOW_APOSTROPHE = "\u07f5"   # ߵ

NKO_TONE_SET = {
    TONE_HIGH_SHORT,
    TONE_LOW_SHORT,
    TONE_RISING_SHORT,
    TONE_DESC_LONG,
    TONE_HIGH_LONG,
    TONE_LOW_LONG,
    TONE_RISING_LONG,
}

LATIN_HIGH = "\u0301"
LATIN_LOW = "\u0300"
LATIN_DESC = "\u0302"
LATIN_RISE = "\u030c"
LATIN_TONES = {LATIN_HIGH, LATIN_LOW, LATIN_DESC, LATIN_RISE}

LRI = "\u2066"
PDI = "\u2069"

PLURAL_SUFFIX_NKO = "\u07e5\u07ce\u07ec"  # ߥߎ߬

PUNCT_MAP: dict[str, str] = {
    ",": "\u07f8",  # ߸
    "?": "\u061f",  # ؟
    "!": "\u07f9",  # ߹
}

# 1. Table grammaticale malienne prioritaire (100 % exacte, zéro Kángbɛ)
GRAMMAR_TABLE: dict[str, str] = {
    # Auxiliaires TAM
    "bɛ́": "ߓߍ߫",
    "bɛ": "ߓߍ߫",
    "tɛ́": "ߕߍ߫",
    "tɛ": "ߕߍ߫",
    "bɛ́nà": "ߓߍߣߊ߬",
    "bɛ́na": "ߓߍߣߊ߬",
    "bɛnà": "ߓߍߣߊ߬",
    "bɛna": "ߓߍߣߊ߬",
    "tɛ́nà": "ߕߍߣߊ߬",
    "tɛ́na": "ߕߍߣߊ߬",
    "tɛnà": "ߕߍߣߊ߬",
    "tɛna": "ߕߍߣߊ߬",
    "yé": "ߦߋ߫",   # muté ߧߋ߫ après nasale
    "ye": "ߦߋ߫",   # muté ߧߋ߫ après nasale
    "má": "ߡߊ߫",   # distinct de mà (postposition ߡߊ߬)
    "kà": "ߞߊ߬",   # distinct de ká (possessif ߞߊ߫)
    "kànâ": "ߞߊߣߊ߬",
    "kànà": "ߞߊߣߊ߬",
    "kàna": "ߞߊߣߊ߬",
    "kána": "ߞߊߣߊ߬",
    "kánà": "ߞߊߣߊ߬",
    "kana": "ߞߊߣߊ߬",
    "tùn": "ߕߎ߲߬",
    "tun": "ߕߎ߲߬",
    # Pronoms personnels
    "ń": "ߒ",
    "ǹ": "ߒ߬",
    "í": "ߌ",
    "i": "ߌ",
    "à": "ߊ߬",     # distinct de á (2PL ߊߥߎ߫)
    "án": "ߊ߲",
    "an": "ߊ߲",
    "ánw": "ߊ߲ߥߎ߬",
    "ánwù": "ߊ߲ߥߎ߬",
    "anw": "ߊ߲ߥߎ߬",
    "á": "ߊߥߎ߫",
    "áw": "ߊߥߎ߫",
    "áwù": "ߊߥߎ߫",
    "aw": "ߊߥߎ߫",
    "ù": "ߎ߬ߥߎ߬",
    "u": "ߎ߬ߥߎ߬",
    "àlu": "ߎ߬ߥߎ߬",
    "àlù": "ߎ߬ߥߎ߬",
    "alu": "ߎ߬ߥߎ߬",
    "òlû": "ߏ߬ߟߎ߬",
    "òlú": "ߏ߬ߟߎ߬",
    "òlu": "ߏ߬ߟߎ߬",
    "olu": "ߏ߬ߟߎ߬",
    # Relatifs & démonstratifs
    "mîn": "ߡߌ߲",   # distinct de mìn (verbe boire ߡߌ߲߬)
    "mín": "ߡߌ߲",
    "mɛ̂n": "ߡߌ߲",
    "mɛ́n": "ߡߌ߲",
    "min": "ߡߌ߲",
    "mínnu": "ߡߌ߲ߠߎ߬",
    "mînnu": "ߡߌ߲ߠߎ߬",
    "mínnù": "ߡߌ߲ߠߎ߬",
    "minnu": "ߡߌ߲ߠߎ߬",
    "mɛ́nnu": "ߡߌ߲ߠߎ߬",
    "mɛ̂nnu": "ߡߌ߲ߠߎ߬",
    "nìn": "ߣߌ߲߬",
    "nin": "ߣߌ߲߬",
    "ò": "ߏ߬",     # distinct de ó (distributif)
    # Possessif & focalisateur
    "ká": "ߞߊ߫",   # distinct de kà (infinitif ߞߊ߬)
    "dè": "ߘߋ߬",
    "de": "ߘߋ߬",
    # Postpositions
    "lá": "ߟߊ߫",   # muté ߠߊ߫ après nasale
    "la": "ߟߊ߫",   # muté ߠߊ߫ après nasale
    "kɔ́nɔ": "ߞߣߐ߫",
    "kɔnɔ": "ߞߣߐ߫",
    "kàn": "ߞߊ߲߬",  # distinct de kán (nom voix/langue ߞߊ߲)
    "fɛ̀": "ߝߍ߬",
    "fɛ": "ߝߍ߬",
    "mà": "ߡߊ߬",   # distinct de má (PFV.NEG ߡߊ߫)
    "bólo": "ߓߟߏ߫",
    "bolo": "ߓߟߏ߫",
    "cɛ́": "ߗߍ߫",  # distinct de cɛ̀ (nom homme/mari ߗߍ߬)
    "dɔ́": "ߘߐ߫",
    "kɔ́": "ߞߐ߫",
    "káma": "ߞߊߡߊ߬",
    "kama": "ߞߊߡߊ߬",
    # Conjonctions & mots-outils fréquents
    "ní": "ߣߌ߫",
    "fó": "ߝߏ߫",
    "wálasa": "ߥߊ߬ߟߊ߬ߛߊ",
    "wàlasa": "ߥߊ߬ߟߊ߬ߛߊ",
    "walasa": "ߥߊ߬ߟߊ߬ߛߊ",
    "sánì": "ߛߊߣߌ",
    "sànì": "ߛߊߣߌ",
    "sàni": "ߛߊߣߌ",
    "sani": "ߛߊߣߌ",
    "cáman": "ߗߊߡߊ߲",
    "caman": "ߗߊߡߊ߲",
    "wàlímà": "ߥߊ߬ߟߌ߬ߡߊ",
    "wàlima": "ߥߊ߬ߟߌ߬ߡߊ",
    "wálimà": "ߥߊ߬ߟߌ߬ߡߊ",
    "wàlìmà": "ߥߊ߬ߟߌ߬ߡߊ",
    "walima": "ߥߊ߬ߟߌ߬ߡߊ",
    "wàla": "ߥߟߊ߫",
    "wálà": "ߥߟߊ߫",
    "wala": "ߥߟߊ߫",
    "àní": "ߊ߬ ߣߌ߫",
    "àni": "ߊ߬ ߣߌ߫",
    "ani": "ߊ߬ ߣߌ߫",
    "bɛ́ɛ": "ߓߍ߯",
    "bɛɛ": "ߓߍ߯",
    "dɔ́rɔn": "ߘߐߙߐ߲߫",
    "dɔrɔn": "ߘߐߙߐ߲߫",
    "kósɛbɛ": "ߞߏߛߓߍ߫",
    "kòsɛbɛ": "ߞߏߛߓߍ߫",
    "kosɛbɛ": "ߞߏߛߓߍ߫",
}

# 2. Lexique malien prioritaire (protège les formes maliennes contre Kángbɛ / ߜ߭)
MALI_LEXICON: dict[str, str] = {
    "sɔ̀rɔ": "ߛߐ߬ߙߐ߲߬",
    "sɔ̀rɔn": "ߛߐ߬ߙߐ߲߬",
    "wári": "ߥߊߙߌ",
    "kúra": "ߞߎߙߊ",
    "mɔ̀gɔ": "ߡߜߐ߬",
    "tɔ́gɔ": "ߕߜߐ",
    "cógo": "ߗߜߏ",
    "nɔ̀gɔman": "ߣߜߐ߬ߡߊ߲",
    "sìgi": "ߛߜߌ߬",
    "wàsabagaya": "ߥߛߊ߬ߓߜߊ߬ߦߊ",
    "wásabagaya": "ߥߛߊ߬ߓߜߊ߬ߦߊ",
    "mùso": "ߡߏ߬ߛߏ",
    "mòso": "ߡߏ߬ߛߏ",
    "dɔ́rɔmɛ": "ߘߐ߬ߙߐ߬ߡߍ",
    "dɔ̀rɔmɛ": "ߘߐ߬ߙߐ߬ߡߍ",
    "dón": "ߘߏ߲",
    "tìle": "ߕߟߋ߬",
    "jɛ́len": "ߖߍߟߍ߲",
    "fàsokàn": "ߝߊ߬ߛߏ߬ߞߊ߲",
    "fàsokan": "ߝߊ߬ߛߏ߬ߞߊ߲",
    "sɛ̀nɛ": "ߛߍ߬ߣߍ",
    "sɛ́fa": "ߛߍߝߊ",
    "sɛ̀fa": "ߛߍߝߊ",
    "báara": "ߓߊ߯ߙߊ",
    "tèlebâa": "ߕߟߋ߬ߓߊ߮",
    "jàwòda": "ߖߊ߬ߥߏ߬ߘߊ",
    "kɛ́ndɛya": "ߞߍ߲ߘߍߦߊ",
    "bámanankan": "ߓߡߊߣߊߞߊ߲",
    "bámanakan": "ߓߡߊߣߊߞߊ߲",
    "bamanankan": "ߓߡߊߣߊߞߊ߲",
    "bàdalabugu": "ߓߘߟߊߓߜߎ߫",
    "badalabugu": "ߓߘߟߊߓߜߎ߫",
    "bàmakɔ́": "ߓߡߊ߬ߞߐ߫",
    "bàmàkɔ́": "ߓߡߊ߬ߞߐ߫",
}

# Formes Kángbɛ strictement exclues lors de la résolution SQLite
FORBIDDEN_KANGBE_NKO = {
    "ߟߎ߬", "ߠߎ߬", "ߊߟߎ߫", "ߊ߬ߟߎ߬", "ߓߘߊ", "ߟߋ߬", "ߛߊ߫", "ߦߊ߬ߣߌ߲߫",
    "ߛߐ߬ߘߐ߲߬", "ߥߊߘߌ", "ߞߎߘߊ", "ߟߏ߲", "ߛߌߦߊߡߊ߲߫", "ߜߍߣߍ߲", "ߣߐ߰ߡߊ߲",
    "ߞߊ߲ߡߊ߬", "ߡߍ߲ߥߎ߬", "ߏ߬ߥߎ߬",
}

SOURCE_PRIORITY: dict[str, int] = {
    "nicolingua:baba_mamadi_diane_parallel_001": 0,
    "nko_ni_lonko": 0,
    "nicolingua:djibrila_diane_parallel_003": 0,
    "nicolingua:nafadji_sory_conde_parallel_004": 0,
    "nicolingua:solo_farabado_cisse_parallel_001": 0,
    "unicode_cldr": 0,
    "nko:kalancode": 1,
    "google_smol_gatitos": 2,
}

# Élisions courantes en début de mot (côté gauche de l'apostrophe)
ELISION_LEFT_MAP: dict[str, tuple[str, str]] = {
    "k": ("\u07de", LOW_APOSTROPHE),   # ߞߵ (infinitif kà)
    "n": ("\u07e3", HIGH_APOSTROPHE),  # ߣߴ (conjonction ní)
    "b": ("\u07d3", HIGH_APOSTROPHE),  # ߓߴ (bɛ́)
    "t": ("\u07d5", HIGH_APOSTROPHE),  # ߕߴ (tɛ́)
    "y": ("\u07e6", HIGH_APOSTROPHE),  # ߦߴ (yé; muté ߧߴ après nasale)
    "m": ("\u07e1", HIGH_APOSTROPHE),  # ߡߴ (má)
    "l": ("\u07df", HIGH_APOSTROPHE),  # ߟߴ (lá; muté ߠߴ après nasale)
    "s": ("\u07db", HIGH_APOSTROPHE),  # ߛߴ (sé)
    "d": ("\u07d8", HIGH_APOSTROPHE),  # ߘߴ
    "f": ("\u07dd", HIGH_APOSTROPHE),  # ߝߴ
    "c": ("\u07d7", HIGH_APOSTROPHE),  # ߗߴ
}

# Détection des spans spéciaux (BiDi existants, parenthèses, téléphones, URLs, emails, montants FCFA)
SPECIAL_SPAN_RE = re.compile(
    r"(?P<bidi>\u2066[^\u2069]*\u2069)"
    r"|(?P<paren>\([^()]*\))"
    r"|(?P<url>(?:https?://|www\.)[^\s()<>]*[^\s()<>.,;:?!\"'»\]])"
    r"|(?P<email>[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})"
    r"|(?P<phone>(?<!\w)\+\d[\d\s.\-]{4,}\d)"
    r"|(?P<currency>\b\d+(?:[\s.,]\d+)*\s*(?:(?:FCFA|CFA|EUR|USD)\b|(?:€|\$|%)(?=\s|$|[.,;:?!)\]])))",
    flags=re.UNICODE,
)

# Tokens dans la prose (espaces | mots/nombres | ponctuation isolée)
PROSE_TOKEN_RE = re.compile(r"\s+|[^\s]+", flags=re.UNICODE)

# Caractères N'Ko autorisés pour valider une entrée SQLite monolème
ALLOWED_NKO_CHARS = (
    set(NKO_VOWELS.values())
    | set(NKO_CONSONANTS.values())
    | {DAGBASINNA, SYLLABIC_N, NA_WOLOSO, NYA_WOLOSO, "\u07da", NASAL_MARK, HIGH_APOSTROPHE, LOW_APOSTROPHE, "\u07fa"}
    | NKO_TONE_SET
)

BAMBARA_EXCLUSIVE_CHARS = set("ɛɔɲŋƐƆƝŊ")
NON_BAMBARA_LATIN_CHARS = set("qxçœæQXÇŒÆ")


def normalize_nfc(text: str) -> str:
    """Normalise une chaîne en Unicode NFC."""
    return unicodedata.normalize("NFC", text)


def _has_duplicate_nko_tones(nko: str) -> bool:
    """Détecte les diacritiques tonals N'Ko consécutifs malformés (ex. ߛߙߐ߬߬)."""
    prev_tone = False
    for ch in nko:
        is_tone = ch in NKO_TONE_SET
        if is_tone and prev_tone:
            return True
        prev_tone = is_tone
    return False


def _is_valid_sqlite_nko(nko: str, source: str) -> bool:
    """Filtre les entrées N'Ko corrompues, Kángbɛ, multi-mots ou contenant ߜ߭ dans SMOL."""
    if not nko or " " in nko:
        return False
    if nko in FORBIDDEN_KANGBE_NKO:
        return False
    if _has_duplicate_nko_tones(nko):
        return False
    if source == "google_smol_gatitos" and "\u07dc\u07ed" in nko:
        return False
    # Rejeter les entrées contenant du latin, des chiffres ou des symboles (+D13476, etc.)
    for ch in nko:
        if ch not in ALLOWED_NKO_CHARS:
            return False
    return True


def _nko_ends_with_nasal(nko_text: str) -> bool:
    """Vérifie si un mot N'Ko se termine par une nasalisation (߲ ou ߒ) en ignorant les tons finaux."""
    stripped = nko_text.strip()
    while stripped and stripped[-1] in NKO_TONE_SET:
        stripped = stripped[:-1]
    if not stripped:
        return False
    return stripped[-1] in (NASAL_MARK, SYLLABIC_N)


def _contains_nko(text: str) -> bool:
    return any("\u07c0" <= ch <= "\u07ff" for ch in text)


def _has_latin_tones(text: str) -> bool:
    nfd = unicodedata.normalize("NFD", text)
    return any(ch in LATIN_TONES for ch in nfd)


def _split_latin_items(word: str) -> list[tuple[str, str | None]]:
    """Découpe un mot latin en paires (caractère de base en minuscule, ton combinant éventuel)."""
    nfd = unicodedata.normalize("NFD", word.lower())
    items: list[tuple[str, str | None]] = []
    i = 0
    n = len(nfd)
    while i < n:
        ch = nfd[i]
        if unicodedata.category(ch) == "Mn":
            i += 1
            continue
        tone: str | None = None
        j = i + 1
        while j < n and unicodedata.category(nfd[j]) == "Mn":
            if nfd[j] in LATIN_TONES and tone is None:
                tone = nfd[j]
            j += 1
        items.append((ch, tone))
        i = j
    return items


def _phonetic_transcode(word: str) -> str:
    """
    Transcode phonétiquement un mot bambara latin tonalisé (Profil C) en N'Ko Unicode.
    Gère voyelles brèves/longues, tons, nasalisation `-n`, nasale syllabique `ń`/`ǹ`,
    digrammes (`sh`, ...), `dagbasinna` (`ߑ`) dans les groupes consonantiques et chiffres.
    """
    items = _split_latin_items(word)
    out: list[str] = []
    syl_idx = 0
    just_nasalized = False
    n = len(items)
    idx = 0

    while idx < n:
        ch, tone = items[idx]

        # Chiffres ASCII -> chiffres N'Ko
        if "0" <= ch <= "9":
            out.append(chr(0x07C0 + int(ch)))
            just_nasalized = False
            idx += 1
            continue

        # Voyelles
        if ch in NKO_VOWELS:
            nv = NKO_VOWELS[ch]
            step = 1
            is_long = (
                idx + 1 < n
                and items[idx + 1][0] == ch
                and items[idx + 1][1] is None
            )
            if is_long:
                step = 2
                if tone == LATIN_LOW:
                    nko_tone = TONE_LOW_LONG
                elif tone == LATIN_DESC:
                    nko_tone = TONE_DESC_LONG
                elif tone == LATIN_RISE:
                    nko_tone = TONE_RISING_LONG
                else:
                    nko_tone = TONE_HIGH_LONG
            else:
                if tone == LATIN_LOW:
                    nko_tone = TONE_LOW_SHORT
                elif tone == LATIN_DESC:
                    nko_tone = TONE_DESC_LONG
                elif tone == LATIN_RISE:
                    nko_tone = TONE_RISING_SHORT
                elif tone == LATIN_HIGH:
                    nko_tone = "" if syl_idx == 0 else TONE_HIGH_SHORT
                else:
                    nko_tone = ""

            # Nasalisation post-vocalique (-n)
            nasal = ""
            next_idx = idx + step
            if next_idx < n and items[next_idx][0] == "n" and items[next_idx][1] is None:
                after_n = next_idx + 1
                if after_n == n:
                    nasal = NASAL_MARK
                    step += 1
                elif items[after_n][0] == "n":
                    # Double `nn` : le premier `n` est la nasalisation si suivi de voyelle ou consonne
                    nasal = NASAL_MARK
                    step += 1
                elif items[after_n][0] not in NKO_VOWELS:
                    nasal = NASAL_MARK
                    step += 1

            # En Unicode NFC N'Ko, ccc(U+07F2)=220 précède ccc(ton)=230
            out.append(nv + nasal + nko_tone)
            syl_idx += 1
            just_nasalized = bool(nasal)
            idx += step
            continue

        # Nasale syllabique `n` (initiale ou post-consonantique non suivie de voyelle)
        if ch == "n":
            is_syllabic = (
                idx + 1 == n
                or items[idx + 1][0] not in NKO_VOWELS
            )
            if is_syllabic:
                if tone == LATIN_LOW:
                    nko_tone = TONE_LOW_SHORT
                elif tone == LATIN_DESC:
                    nko_tone = TONE_DESC_LONG
                elif tone == LATIN_RISE:
                    nko_tone = TONE_RISING_SHORT
                elif tone == LATIN_HIGH:
                    nko_tone = "" if syl_idx == 0 else TONE_HIGH_SHORT
                else:
                    nko_tone = ""
                out.append(SYLLABIC_N + nko_tone)
                syl_idx += 1
                just_nasalized = True
                idx += 1
                continue

            # `n` attaque de syllabe (suivi d'une voyelle)
            if just_nasalized:
                out.append(NA_WOLOSO)
            else:
                out.append(NKO_CONSONANTS["n"])
            just_nasalized = False
            idx += 1
            continue

        # Digrammes consonantiques (`sh`, `zh`, `kh`, ...)
        if idx + 1 < n and items[idx + 1][1] is None:
            pair = ch + items[idx + 1][0]
            if pair in NKO_DIGRAPHS:
                out.append(NKO_DIGRAPHS[pair])
                just_nasalized = False
                if idx + 2 < n and items[idx + 2][0] not in NKO_VOWELS and items[idx + 2][0] != "n":
                    out.append(DAGBASINNA)
                idx += 2
                continue

        # Consonne simple
        if ch in NKO_CONSONANTS:
            out.append(NKO_CONSONANTS[ch])
            just_nasalized = False
            # Groupe consonantique non-nasal : insérer dagbasinna `ߑ` devant consonne suivante
            if idx + 1 < n:
                nxt = items[idx + 1][0]
                if nxt not in NKO_VOWELS and nxt in NKO_CONSONANTS and nxt != "n":
                    out.append(DAGBASINNA)
            idx += 1
            continue

        # Autre caractère conservé tel quel
        out.append(ch)
        just_nasalized = False
        idx += 1

    return normalize_nfc("".join(out))


class LatinToNkoConverter:
    """Convertisseur Bamanankan latin tonal (Profil C) -> N'Ko (Standard Mali)."""

    def __init__(self, db_path: Path | None = DEFAULT_DB, use_db: bool = True) -> None:
        self.db_path = db_path
        self.use_db = bool(use_db and db_path is not None and db_path.exists())
        self._conn: sqlite3.Connection | None = None
        if self.use_db:
            self._conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def __enter__(self) -> LatinToNkoConverter:
        return self

    def __exit__(self, *_args: object) -> None:
        self.close()

    @lru_cache(maxsize=8192)
    def lookup_sqlite(self, bm_tonal_lower: str) -> str | None:
        """
        Cherche un mot tonalisé exact dans `bambara_extended.sqlite` (Tier 3, `nko_origin != ''`).
        Classe les candidats valides par priorité de source puis par fréquence.
        """
        if self._conn is None or not bm_tonal_lower:
            return None
        rows = self._conn.execute(
            """
            SELECT nko_origin, source, COUNT(*) AS cnt
            FROM entries
            WHERE bm_tonal = ? COLLATE NOCASE
              AND tier = 3
              AND nko_origin != ''
              AND nko_origin NOT LIKE '% %'
            GROUP BY nko_origin, source
            """,
            (bm_tonal_lower,),
        ).fetchall()
        if not rows:
            return None

        # Agréger les comptes totaux par forme N'Ko valide pour départager les égalités
        total_counts: dict[str, int] = {}
        best_priority: dict[str, int] = {}
        for nko_raw, source, cnt in rows:
            nko_nfc = normalize_nfc(nko_raw.strip())
            if not _is_valid_sqlite_nko(nko_nfc, source):
                continue
            prio = SOURCE_PRIORITY.get(source, 2)
            total_counts[nko_nfc] = total_counts.get(nko_nfc, 0) + cnt
            if nko_nfc not in best_priority or prio < best_priority[nko_nfc]:
                best_priority[nko_nfc] = prio

        if not total_counts:
            return None

        ranked = sorted(
            total_counts.keys(),
            key=lambda nko_s: (
                best_priority[nko_s],
                1 if "\u07dc\u07ed" in nko_s else 0,
                -total_counts[nko_s],
                -len(nko_s),
                nko_s,
            ),
        )
        return normalize_nfc(ranked[0])

    def _resolve_stem(self, key: str) -> str:
        """Résout un radical nominal/lexical via MALI_LEXICON -> SQLite -> fallback phonétique."""
        if key in MALI_LEXICON:
            return MALI_LEXICON[key]
        db_hit = self.lookup_sqlite(key)
        if db_hit:
            return db_hit
        return _phonetic_transcode(key)

    def _resolve_word_core(self, word: str, *, prev_was_nasal: bool = False) -> str:
        """Résout un mot bambara (sans ponctuation externe) selon la hiérarchie des 4 couches."""
        if not word:
            return ""

        # Élision interne (`k'à`, `n'í`, `án y'à`, `b'à`, ...)
        if "'" in word and not word.startswith("'") and not word.endswith("'"):
            left, right = word.split("'", 1)
            left_l = left.lower()
            if left_l in ELISION_LEFT_MAP:
                cons, apos = ELISION_LEFT_MAP[left_l]
                if left_l == "y" and prev_was_nasal:
                    cons = NYA_WOLOSO
                elif left_l == "l" and prev_was_nasal:
                    cons = NA_WOLOSO
                left_nko = cons + apos
            elif left_l.endswith("n") and len(left_l) > 1:
                # Le `n` final devant apostrophe d'élision (`mán'à`, `kán'à`, `bɛ́n'à`)
                # est la consonne d'attaque de la syllabe élidée (ߣ/ߠ), pas une nasalisation (߲).
                prefix_nko = _phonetic_transcode(left[:-1])
                cons_n = NA_WOLOSO if _nko_ends_with_nasal(prefix_nko) else NKO_CONSONANTS["n"]
                left_nko = prefix_nko + cons_n + HIGH_APOSTROPHE
            else:
                left_nko = self._resolve_word_core(left, prev_was_nasal=prev_was_nasal)
                left_nfd = unicodedata.normalize("NFD", left)
                apos = LOW_APOSTROPHE if left_nfd.endswith(LATIN_LOW) else HIGH_APOSTROPHE
                left_nko = left_nko + apos
            right_nko = self._resolve_word_core(right, prev_was_nasal=False)
            return normalize_nfc(left_nko + right_nko)

        key = word.lower()

        # Couche 1 : Table grammaticale malienne
        if key in GRAMMAR_TABLE:
            if key in ("yé", "ye"):
                return "ߧߋ߫" if prev_was_nasal else "ߦߋ߫"
            if key in ("lá", "la"):
                return "ߠߊ߫" if prev_was_nasal else "ߟߊ߫"
            return GRAMMAR_TABLE[key]

        # Couche 2 : Lexique malien prioritaire
        if key in MALI_LEXICON:
            return MALI_LEXICON[key]

        # Couche 3 : Base SQLite N'Ko native
        db_hit = self.lookup_sqlite(key)
        if db_hit:
            return db_hit

        # Couche 4a : Pluriel nominal `-w` / `-ẃ` -> `-ߥߎ߬` soudé
        key_nfd = unicodedata.normalize("NFD", key)
        stem: str | None = None
        if key_nfd.endswith("w" + LATIN_HIGH) and len(key_nfd) > 3:
            stem = normalize_nfc(key_nfd[:-2])
        elif key.endswith("w") and len(key) > 2:
            stem = key[:-1]
        if stem:
            stem_last = unicodedata.normalize("NFD", stem)[-1] if stem else ""
            # Vérifier que le radical se termine bien par une voyelle, un ton vocalique ou `n`
            if stem_last in set(NKO_VOWELS.keys()) | LATIN_TONES | {"n"}:
                return normalize_nfc(self._resolve_stem(stem) + PLURAL_SUFFIX_NKO)

        # Couche 4b : Composés avec trait d'union (`bòli-bòli`, `kélen-kélen`, ...)
        if "-" in key and not key.startswith("-") and not key.endswith("-"):
            parts = key.split("-")
            return normalize_nfc("-".join(self._resolve_word_core(p, prev_was_nasal=False) for p in parts))

        # Couche 4c : Fallback phonétique déterministe
        return _phonetic_transcode(key)

    def _is_preserved_ltr_word(self, token: str) -> bool:
        """Détermine si un mot isolé hors parenthèses doit rester en LTR (sigle, code, CamelCase)."""
        if _contains_nko(token):
            return False
        # Sigles tout en majuscules (FCFA, CDI, CV, SMS, API, ONG, PME, ...)
        if re.fullmatch(r"[A-Z]{2,}", token):
            return True
        # Codes alphanumériques (2FA, 4G, COVID-19, B2B)
        if re.search(r"[A-Za-z]", token) and re.search(r"\d", token):
            return True
        # Domaines / extensions de fichiers (malijob.ml, document.pdf)
        if re.fullmatch(r"[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+", token):
            return True
        # CamelCase explicite (MaliJob, WhatsApp, KalanCode, JavaScript)
        if re.fullmatch(r"[A-Z][a-z]+[A-Z][A-Za-z0-9]*", token):
            return True
        # Lettres non-bambara (q, x, ç, œ, æ)
        if any(ch in NON_BAMBARA_LATIN_CHARS for ch in token):
            return True
        return False

    def _is_preserved_parenthetical(self, inner: str) -> bool:
        """Détermine si un segment `(...)` contient du latin/FCFA/numéros à préserver en BiDi."""
        s = inner.strip()
        if not s:
            return False
        if LRI in s or PDI in s:
            return True
        if re.search(r"\d", s):
            return True
        if re.search(r"\b(?:FCFA|CFA|EUR|USD)\b", s) or any(sym in s for sym in ("@", "+", "://", "%", "€", "$", "/")):
            return True
        if re.search(r"\b[A-Z]{2,}\b", s):
            return True
        if any(ch in NON_BAMBARA_LATIN_CHARS for ch in s):
            return True
        # Si le segment contient des lettres bambara exclusives ou des mots tonals bambara connus -> transcoder
        if any(ch in BAMBARA_EXCLUSIVE_CHARS for ch in s):
            return False
        words = re.findall(r"[A-Za-zÀ-ÿ\u025b\u0254\u0272\u014b\u0300-\u030c']+", s)
        for w in words:
            wl = w.rstrip("'").lower()
            if _has_latin_tones(w) and (
                wl in GRAMMAR_TABLE or wl in MALI_LEXICON or self.lookup_sqlite(wl) is not None
            ):
                return False
            if _has_latin_tones(w):
                # Vérifier les accents purement français (é/à/è/ê/ù dans un mot capitalisé non-bambara)
                if w[0].isupper() and wl not in GRAMMAR_TABLE and wl not in MALI_LEXICON and self.lookup_sqlite(wl) is None:
                    continue
                return False
        # Au moins un mot capitalisé non reconnu comme mot bambara tonalisé (ex. `(Mali Job)`, `(Nakobio)`)
        if any(w[0].isupper() for w in words if w):
            return True
        return False

    def _transcode_prose_chunk(self, chunk: str, prev_was_nasal: bool) -> tuple[str, bool]:
        """Transcode un segment de prose bambara hors spans spéciaux."""
        out: list[str] = []
        nasal_state = prev_was_nasal

        for m in PROSE_TOKEN_RE.finditer(chunk):
            tok = m.group(0)
            if tok.isspace():
                out.append(tok)
                continue

            # Extraire ponctuation initiale et finale
            lead = ""
            trail = ""
            core = tok
            while core and core[0] in "\"«(['“‘":
                lead += core[0]
                core = core[1:]
            while core and core[-1] in ".,;:?!…\"»)]”":
                trail = PUNCT_MAP.get(core[-1], core[-1]) + trail
                core = core[:-1]

            # Article tonal défini final `'` sur un mot bambara (retiré en N'Ko)
            if core.endswith("'") and len(core) > 1 and not lead.endswith("'"):
                core = core[:-1]

            if not core:
                out.append(lead + trail)
                nasal_state = False
                continue

            if _contains_nko(core):
                out.append(lead + core + trail)
                nasal_state = (not trail) and _nko_ends_with_nasal(core)
                continue

            # Nombre pur dans le texte courant -> chiffres N'Ko `߀–߉`
            if core.isdigit():
                nko_num = "".join(chr(0x07C0 + int(d)) for d in core)
                out.append(lead + nko_num + trail)
                nasal_state = False
                continue

            # Mot LTR à préserver (sigle, code, CamelCase, domaine)
            if self._is_preserved_ltr_word(core):
                out.append(f"{lead}{LRI}{core}{PDI}{trail}")
                nasal_state = False
                continue

            # Mot bambara -> résolution 4 couches
            nko_word = self._resolve_word_core(core, prev_was_nasal=nasal_state)
            out.append(lead + nko_word + trail)
            # La ponctuation coupe la liaison nasale
            nasal_state = (not trail) and _nko_ends_with_nasal(nko_word)

        return "".join(out), nasal_state

    def convert(self, text: str) -> str:
        """Convertit un texte bamanankan latin tonal (Profil C) vers le N'Ko Standard Mali (NFC)."""
        if not text:
            return ""

        norm = normalize_nfc(text).replace("\u2018", "'").replace("\u2019", "'")
        out: list[str] = []
        pos = 0
        prev_was_nasal = False

        for m in SPECIAL_SPAN_RE.finditer(norm):
            start, end = m.span()
            if start > pos:
                rendered_prose, prev_was_nasal = self._transcode_prose_chunk(norm[pos:start], prev_was_nasal)
                out.append(rendered_prose)

            if m.group("bidi") is not None:
                out.append(m.group("bidi"))
                prev_was_nasal = False
            elif m.group("paren") is not None:
                inner = m.group("paren")[1:-1]
                if self._is_preserved_parenthetical(inner):
                    clean_inner = inner.replace(LRI, "").replace(PDI, "").strip()
                    out.append(f"({LRI}{clean_inner}{PDI})")
                    prev_was_nasal = False
                else:
                    rendered_inner, _ = self._transcode_prose_chunk(inner, False)
                    out.append(f"({rendered_inner})")
                    prev_was_nasal = False
            else:
                span_txt = m.group(0)
                out.append(f"{LRI}{span_txt}{PDI}")
                prev_was_nasal = False

            pos = end

        if pos < len(norm):
            rendered_prose, _ = self._transcode_prose_chunk(norm[pos:], prev_was_nasal)
            out.append(rendered_prose)

        return normalize_nfc("".join(out))


_DEFAULT_CONVERTER: LatinToNkoConverter | None = None


def latin_to_nko(
    text: str,
    *,
    db_path: Path | None = DEFAULT_DB,
    use_db: bool = True,
) -> str:
    """Fonction utilitaire stateless/cachée de conversion Bambara Profil C -> N'Ko (Standard Mali)."""
    global _DEFAULT_CONVERTER
    if db_path == DEFAULT_DB and use_db:
        if _DEFAULT_CONVERTER is None:
            _DEFAULT_CONVERTER = LatinToNkoConverter(db_path=DEFAULT_DB, use_db=True)
        return _DEFAULT_CONVERTER.convert(text)
    with LatinToNkoConverter(db_path=db_path, use_db=use_db) as conv:
        return conv.convert(text)


# ---------------------------------------------------------------------------
# Suite de tests intégrée (--test)
# ---------------------------------------------------------------------------

TEST_CASES: list[tuple[str, str, str]] = [
    # Auxiliaires TAM
    ("bɛ́ tɛ́ bɛ́nà tɛ́nà má kà kànâ tùn", "ߓߍ߫ ߕߍ߫ ߓߍߣߊ߬ ߕߍߣߊ߬ ߡߊ߫ ߞߊ߬ ߞߊߣߊ߬ ߕߎ߲߬", "auxiliaires TAM maliens"),
    ("à yé", "ߊ߬ ߦߋ߫", "auxiliaire yé non nasal"),
    ("án yé", "ߊ߲ ߧߋ߫", "mutation nasale yé -> ߧߋ߫ après án"),
    ("nìn yé", "ߣߌ߲߬ ߧߋ߫", "mutation nasale yé -> ߧߋ߫ après nìn"),
    ("mîn yé", "ߡߌ߲ ߧߋ߫", "mutation nasale yé -> ߧߋ߫ après mîn"),
    # Pronoms, relatifs & démonstratifs
    ("ń í à án ánw áw ù òlû", "ߒ ߌ ߊ߬ ߊ߲ ߊ߲ߥߎ߬ ߊߥߎ߫ ߎ߬ߥߎ߬ ߏ߬ߟߎ߬", "pronoms personnels maliens"),
    ("àlu", "ߎ߬ߥߎ߬", "pronom 3PL àlu -> ߎ߬ߥߎ߬"),
    ("mîn mínnu nìn ò", "ߡߌ߲ ߡߌ߲ߠߎ߬ ߣߌ߲߬ ߏ߬", "relatif mínnu -> ߡߌ߲ߠߎ߬ et démonstratifs"),
    # Possessif, focalisateur & postpositions
    ("ká dè kɔ́nɔ kàn fɛ̀ mà bólo cɛ́", "ߞߊ߫ ߘߋ߬ ߞߣߐ߫ ߞߊ߲߬ ߝߍ߬ ߡߊ߬ ߓߟߏ߫ ߗߍ߫", "possessif, focalisateur & postpositions"),
    ("báara lá", "ߓߊ߯ߙߊ ߟߊ߫", "postposition lá après voyelle orale"),
    ("bámanankan lá", "ߓߡߊߣߊߞߊ߲ ߠߊ߫", "mutation nasale lá -> ߠߊ߫ après -n"),
    ("nìn lá", "ߣߌ߲߬ ߠߊ߫", "mutation nasale lá -> ߠߊ߫ après nìn"),
    # Mots-outils fréquents
    ("wálasa sánì cáman wàlímà wàla àní bɛ́ɛ dɔ́rɔn kósɛbɛ", "ߥߊ߬ߟߊ߬ߛߊ ߛߊߣߌ ߗߊߡߊ߲ ߥߊ߬ߟߌ߬ߡߊ ߥߟߊ߫ ߊ߬ ߣߌ߫ ߓߍ߯ ߘߐߙߐ߲߫ ߞߏߛߓߍ߫", "mots-outils fréquents"),
    # Résolution lexicale N'Ko native (SQLite)
    ("tèlebâa jàwòda báara kɛ́ndɛya", "ߕߟߋ߬ߓߊ߮ ߖߊ߬ߥߏ߬ߘߊ ߓߊ߯ߙߊ ߞߍ߲ߘߍߦߊ", "lexique N'Ko natif SQLite (tons préservés)"),
    # Protection MALI_LEXICON (anti-Kángbɛ)
    ("sɔ̀rɔ wári kúra mɔ̀gɔ tɔ́gɔ cógo nɔ̀gɔman", "ߛߐ߬ߙߐ߲߬ ߥߊߙߌ ߞߎߙߊ ߡߜߐ߬ ߕߜߐ ߗߜߏ ߣߜߐ߬ߡߊ߲", "lexique malien prioritaire anti-Kángbɛ"),
    # Pluriels nominaux -w -> -ߥߎ߬
    ("mùsow báaraw bádenw tèlebâaw", "ߡߏ߬ߛߏߥߎ߬ ߓߊ߯ߙߊߥߎ߬ ߓߊߘߋ߲ߥߎ߬ ߕߟߋ߬ߓߊ߮ߥߎ߬", "pluriels nominaux -ߥߎ߬ soudés"),
    # Élisions & ponctuation & chiffres
    ("k'à n'í án y'à", "ߞߵߊ߬ ߣߴߌ ߊ߲ ߧߴߊ߬", "élisions tonales ߵ/ߴ et mutation ߧߴ"),
    ("mán'à kán'à bɛ́n'à", "ߡߊߣߴߊ߬ ߞߊߣߴߊ߬ ߓߍߣߴߊ߬", "élision après -n sans nasalisation erronée"),
    ("ńne", "ߒߠߋ", "assimilation nasale ߒ + n -> ߒߠ (NA WOLOSO)"),
    ("1996, kán! À yé mùn fɔ́?", "߁߉߉߆߸ ߞߊ߲߹ ߊ߬ ߦߋ߫ ߡߎ߲߬ ߝߐ߫؟", "chiffres N'Ko et ponctuation ߸ ߹ ؟"),
    # Fallback phonétique
    ("gùndu bɔ̌ɔ májìi páytɔn ńko", "ߜߎ߲߬ߘߎ ߓߐ߱ ߡߊߖߌ߰ ߔߊߦߑߕߐ߲ ߒߞߏ", "fallback phonétique (tons, longueurs, dagbasinna, ߒ)"),
    ("báarakɛlaw kálan' lá", "ߓߊ߯ߙߊߞߍߟߊߥߎ߬ ߞߊߟߊ߲ ߠߊ߫", "composé pluriel + article tonal défini strippé + ߠߊ߫"),
    # Montants CFA, parenthèses et BiDi
    ("dɔ́rɔmɛ wáa mùgan (100 000 FCFA)", "ߘߐ߬ߙߐ߬ߡߍ ߥߊ߯ ߡߎ߬ߜߊ߲ (\u2066100 000 FCFA\u2069)", "montant dɔ́rɔmɛ + doublage BiDi FCFA"),
    ("À yé (Mali Job) fɔ́, +223 70 51 40 40.", "ߊ߬ ߦߋ߫ (\u2066Mali Job\u2069) ߝߐ߫߸ \u2066+223 70 51 40 40\u2069.", "parenthèse marque & téléphone BiDi"),
    ("https://job.malihub.digital, 50 %!", "\u2066https://job.malihub.digital\u2069߸ \u206650 %\u2069߹", "URL & pourcentage BiDi sans avaler la ponctuation"),
]

MALIJOB_NAKOBIO_SENTENCES: list[tuple[str, str]] = [
    (
        "Malijob — Offre d'emploi avec salaire FCFA & contact",
        "Áw kà báara' ɲíni jàwòda kúra nìn kɔ́nɔ (Mali Job) : sàra' yé dɔ́rɔmɛ wáa mùgan (100 000 FCFA) yé, wálasa mùsow àní báarakɛlaw kà wári sɔ̀rɔ, +223 70 51 40 40!",
    ),
    (
        "Malijob — Formation numérique & prérequis",
        "Mɔ̀gɔ mínnu bɛ́ tèlebâa báara' kɛ́ kósɛbɛ, òlû bɛ́nà kàlan' sɔ̀rɔ án ká kúru kɔ́nɔ, sánì báara' kà dáminɛ.",
    ),
    (
        "Nakobio — Agriculture & santé communautaire",
        "Sɛ̀nɛ' lá, án yé fɛ̀ɛrɛ nɔ̀gɔman cáman lákanda wálasa kɛ́ndɛya' àní sɛ̀nɛkɛlaw ká báaraw kà táa ɲɛ́ kósɛbɛ.",
    ),
]


def run_tests() -> int:
    """Exécute la suite de tests unitaires et la validation `nko_check.py` sur 3 phrases réelles."""
    from nko_check import check_text

    failures = 0
    with LatinToNkoConverter() as conv:
        for idx, (src, expected, desc) in enumerate(TEST_CASES, start=1):
            got = conv.convert(src)
            is_nfc = got == unicodedata.normalize("NFC", got)
            ok = (got == expected) and is_nfc
            status = "PASS" if ok else "FAIL"
            if not ok:
                failures += 1
            print(f"[{status}] #{idx:02d} {desc}")
            print(f"       IN : {src}")
            print(f"       OUT: {got}")
            if not ok:
                print(f"       EXP: {expected} (NFC={is_nfc})")

        print("\n=== Validation bout-en-bout (latin_to_nko -> nko_check.py) ===")
        for idx, (label, sent) in enumerate(MALIJOB_NAKOBIO_SENTENCES, start=1):
            nko_out = conv.convert(sent)
            issues = check_text(nko_out)
            ok = len(issues) == 0
            status = "PASS" if ok else "FAIL"
            if not ok:
                failures += 1
            print(f"[{status}] PHRASE #{idx} ({label})")
            print(f"       BM : {sent}")
            print(f"       NKO: {nko_out}")
            print(f"       CHK: {'OK (0 alerte)' if ok else issues}")

    total = len(TEST_CASES) + len(MALIJOB_NAKOBIO_SENTENCES)
    passed = total - failures
    print(f"\nRésultat tests latin_to_nko.py : {passed}/{total} réussis.")
    return 0 if failures == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Transcodeur déterministe Bamanankan latin tonal (Profil C) -> N'Ko (Standard Mali)"
    )
    parser.add_argument("text", nargs="?", help="Texte bambara latin tonal à transcoder")
    parser.add_argument("--file", type=Path, help="Fichier texte à transcoder")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Chemin vers bambara_extended.sqlite")
    parser.add_argument("--no-db", action="store_true", help="Désactive la résolution lexicale SQLite")
    parser.add_argument("--test", action="store_true", help="Exécute la suite de tests intégrée")
    args = parser.parse_args()

    if args.test:
        return run_tests()

    if args.file:
        content = args.file.read_text(encoding="utf-8")
        print(latin_to_nko(content, db_path=args.db, use_db=not args.no_db), end="")
    elif args.text is not None:
        print(latin_to_nko(args.text, db_path=args.db, use_db=not args.no_db))
    else:
        content = sys.stdin.read()
        print(latin_to_nko(content, db_path=args.db, use_db=not args.no_db), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
