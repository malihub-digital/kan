#!/usr/bin/env python3
"""
Vérificateur automatique de conformité Bamanankan-N'Ko (Standard Mali).
Contrôle :
  1. Normalisation Unicode NFC
  2. Absence de résidus Kángbɛ (Maninkakan de Guinée) avec suggestions maliennes
  3. Doublage et isolation BiDi (\u2066...\u2069) des montants CFA (ߛߍߝߊ / FCFA)
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

KANGBE_PATTERNS = [
    (r"(?<!\S)ߟߎ߬(?!\S)", "ߟߎ߬", "pluriel -ߥߎ߬ soudé au nom"),
    (r"(?<!\S)ߠߎ߬(?!\S)", "ߠߎ߬", "pluriel -ߥߎ߬ soudé au nom"),
    (r"(?<!\S)ߊߟߎ߫(?!\S)", "ߊߟߎ߫", "ߊߥߎ߫ (2PL Mali)"),
    (r"(?<!\S)ߊ߬ߟߎ߬(?!\S)", "ߊ߬ߟߎ߬", "ߎ߬ߥߎ߬ (3PL Mali)"),
    (r"(?<!\S)ߓߘߊ(?!\S)", "ߓߘߊ", "accompli -ߙߊ߫ / -ߟߊ߫ / -ߠߊ߫"),
    (r"(?<!\S)ߘߌ߫(?!\S)", "ߘߌ߫", "ߓߍߣߊ߬ (si futur ; OK si verbe 'donner')"),
    (r"(?<!\S)ߟߋ߬(?!\S)", "ߟߋ߬", "ߘߋ߬ (focalisateur Mali)"),
    (r"(?<!\S)ߛߊ߫(?!\S)", "ߛߊ߫", "ߥߊ߬ߟߊ߬ߛߊ (wálasa)"),
    (r"(?<!\S)ߦߊ߬ߣߌ߲߫(?!\S)", "ߦߊ߬ߣߌ߲߫", "ߛߊߣߌ (sánì)"),
    (r"ߛߐ߬ߘߐ߲߬", "ߛߐ߬ߘߐ߲߬", "ߛߐ߬ߙߐ߲߬ (sɔ̀rɔ)"),
    (r"(?<!\S)ߥߊߘߌ(?!\S)", "ߥߊߘߌ", "ߥߊߙߌ (wári)"),
    (r"(?<!\S)ߞߎߘߊ(?!\S)", "ߞߎߘߊ", "ߞߎߙߊ (kúra)"),
    (r"(?<!\S)ߟߏ߲(?!\S)", "ߟߏ߲", "ߘߏ߲ / ߕߟߋ߬ (dón / tìle)"),
    (r"(?<!\S)ߛߌߦߊߡߊ߲߫(?!\S)", "ߛߌߦߊߡߊ߲߫", "ߗߊߡߊ߲ (cáman)"),
    (r"(?<!\S)ߜߍߣߍ߲(?!\S)", "ߜߍߣߍ߲", "ߖߍߟߍ߲ (jɛ́len)"),
    (r"ߣߐ߰ߡߊ߲", "ߣߐ߰ߡߊ߲", "ߣߜߐ߬ߡߊ߲ (nɔ̀gɔman)"),
    (r"(?<!\S)ߞߊ߲ߡߊ߬(?!\S)", "ߞߊ߲ߡߊ߬", "ߞߊߡߊ߬ (káma)"),
    (r"(?<!\S)ߡߍ߲ߥߎ߬(?!\S)", "ߡߍ߲ߥߎ߬", "ߡߌ߲ߠߎ߬ (mínnu)"),
    (r"(?<!\S)ߏ߬ߥߎ߬(?!\S)", "ߏ߬ߥߎ߬", "ߏ߬ߟߎ߬ (òlû)"),
    (r"ߊߥߎ߫\s+ߦߋ߫", "ߊߥߎ߫ ߦߋ߫", "ߊߥߎ߫ ߞߊ߬ (impératif/subjonctif Mali)"),
    (r"ߒߞߏ\s+ߘߐ߫", "ߒߞߏ ߘߐ߫", "ߒߞߏ ߟߊ߫ (« en N'Ko » en bambara malien)"),
]


def check_text(text: str) -> list[str]:
    issues: list[str] = []

    # 1. NFC check
    if text != unicodedata.normalize("NFC", text):
        issues.append("[NFC] Le texte n'est pas normalisé en Unicode NFC.")

    # 2. Kángbɛ residue checks
    for pattern, label, suggestion in KANGBE_PATTERNS:
        matches = list(re.finditer(pattern, text))
        if matches:
            issues.append(
                f"[KANGBE] « {label} » trouvé ({len(matches)}x) → préférer : {suggestion}"
            )

    # 3. CFA / BiDi check
    if "ߛߍߝߊ" in text or "FCFA" in text:
        if "FCFA" not in text:
            issues.append(
                "[CFA] Montant « ߛߍߝߊ » détecté sans doublage « (… FCFA) » en français."
            )
        elif "\u2066" not in text or "\u2069" not in text:
            issues.append(
                "[BIDI] Montant FCFA détecté sans marqueurs d'isolation Unicode LRI (\\u2066) ... PDI (\\u2069)."
            )

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Vérifie un texte N'Ko selon la norme Bamanankan-N'Ko (Mali)."
    )
    parser.add_argument("text", nargs="?", help="Texte N'Ko à vérifier")
    parser.add_argument("--file", type=Path, help="Fichier texte/markdown à vérifier")
    args = parser.parse_args()

    if args.file:
        content = args.file.read_text(encoding="utf-8")
    elif args.text:
        content = args.text
    else:
        content = sys.stdin.read()

    issues = check_text(content)
    if not issues:
        print("OK: NFC valide, aucun résidu Kángbɛ détecté, règles CFA/BiDi conformes.")
        return 0

    print(f"ALERTES ({len(issues)}) :")
    for issue in issues:
        print(f"  - {issue}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
