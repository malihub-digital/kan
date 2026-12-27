#!/usr/bin/env python3
"""
bamadaba_check.py — Outil CLI de lookup, normalisation Unicode (NFC) et
vérification orthographique/tonale du bamanankan (Profil C — CBR / Konta & Vydrin)
connecté à la base SQLite Bamadaba.

Usage:
  python3 bamadaba_check.py lookup <mot> [--fr] [--limit 10]
  python3 bamadaba_check.py check "<phrase bambara tonalisée>" [--json]
  python3 bamadaba_check.py check --file <chemin> [--json]
  python3 bamadaba_check.py normalize "<texte>"
"""
import argparse
import json
import os
import re
import sqlite3
import sys
import unicodedata

from pathlib import Path

DEFAULT_DB = os.environ.get(
    "KAN_BAMADABA_DB",
    str(Path(__file__).resolve().parent.parent / "build" / "bamadaba.sqlite"),
)

TONE_MARKS = {"\u0300", "\u0301", "\u0302", "\u030c"}

# Mots grammaticaux monosyllabiques dont le ton est facultatif selon Konta & Vydrin (2014) §3.2.4
# (sauf kà infinitif qui doit être marqué)
OPTIONAL_TONE_GRAM = {
    "ye", "bɛ", "tɛ", "ma", "na", "la", "ra", "fɛ", "kan", "kɔnɔ",
    "ni", "wa", "de", "dɛ", "ko", "kɔ", "bi", "ka",
}


def normalize_nfc(text: str) -> str:
    """Normalise en Unicode NFC (précompose á/à/é/è/í/ì/ó/ò/ú/ù, garde ɛ+U+0301/U+0300)."""
    return unicodedata.normalize("NFC", text)


def detone(text: str) -> str:
    """Supprime uniquement les diacritiques tonals (grave, aigu, circonflexe, caron)."""
    nfd = unicodedata.normalize("NFD", text)
    stripped = "".join(ch for ch in nfd if ch not in TONE_MARKS)
    return unicodedata.normalize("NFC", stripped)


def has_tone(text: str) -> bool:
    nfd = unicodedata.normalize("NFD", text)
    return any(ch in TONE_MARKS for ch in nfd)


def tokenize(text: str):
    """Extrait les tokens bambara (préserve ɛ, ɔ, ɲ, ŋ, diacritiques combinants et apostrophe finale ')."""
    # Normalise les apostrophes typographiques en apostrophe droite
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    # Capture les mots avec lettres, marques combinantes, apostrophe interne/finale et trait d'union
    pattern = re.compile(r"[^\s.,;:!?()\[\]«»\"…—–/0-9]+")
    raw_tokens = pattern.findall(text)
    tokens = []
    for tok in raw_tokens:
        # Gère les élisions courantes en début de mot (ex: b'á, y'á, k'à, n'í)
        if "'" in tok[:-1]:
            parts = tok.split("'")
            for i, p in enumerate(parts):
                if not p:
                    continue
                if i < len(parts) - 1:
                    tokens.append(p + "'")
                else:
                    tokens.append(p)
        else:
            tokens.append(tok)
    return tokens


def strip_inflections(token: str):
    """
    Retourne une liste de candidats de base (lemme potentiel) à tester dans Bamadaba
    en retirant l'article tonal (') et/ou le pluriel (-w / -ẃ).
    """
    candidates = [token]
    base = token
    # Article tonal final
    if base.endswith("'"):
        base = base[:-1]
        if base:
            candidates.append(base)
    # Pluriel sans article tonal (-ẃ) ou standard (-w)
    base_nfd = unicodedata.normalize("NFD", base)
    if base_nfd.endswith("w\u0301"):
        stem = unicodedata.normalize("NFC", base_nfd[:-2])
        if stem:
            candidates.append(stem)
    elif base.endswith("w") and len(base) > 2:
        candidates.append(base[:-1])
    return list(dict.fromkeys(candidates))


def query_by_plain(conn, plain_lower: str):
    cur = conn.cursor()
    rows = cur.execute(
        """
        SELECT DISTINCT lemma_tonal, pos, gloss_fr
        FROM entries
        WHERE lower(lemma_plain) = ?
        UNION
        SELECT DISTINCT v.variant_tonal, e.pos, e.gloss_fr
        FROM variants v
        JOIN entries e ON e.id = v.entry_id
        WHERE lower(v.variant_plain) = ?
        """,
        (plain_lower, plain_lower),
    ).fetchall()
    return [{"tonal": normalize_nfc(r[0]), "pos": r[1] or "", "gloss_fr": r[2] or ""} for r in rows]


def cmd_lookup(conn, term: str, by_fr: bool, limit: int):
    cur = conn.cursor()
    if by_fr:
        rows = cur.execute(
            """
            SELECT lemma_tonal, lemma_plain, pos, gloss_fr, gloss_fr_variants
            FROM entries
            WHERE lower(gloss_fr) LIKE ? OR lower(gloss_fr_variants) LIKE ?
            ORDER BY length(gloss_fr) ASC
            LIMIT ?
            """,
            (f"%{term.lower()}%", f"%{term.lower()}%", limit),
        ).fetchall()
        if not rows:
            print(f"Aucun résultat français pour '{term}'.")
            return
        for r in rows:
            print(f"{normalize_nfc(r[0]):<20} ({r[2] or '?':<6}) — {r[3] or ''} {f'[{r[4]}]' if r[4] else ''}")
    else:
        plain = detone(term).lower()
        rows = cur.execute(
            """
            SELECT e.id, e.lemma_tonal, e.pos, e.gloss_fr, e.semantic_notes
            FROM entries e
            WHERE lower(e.lemma_plain) = ?
            LIMIT ?
            """,
            (plain, limit),
        ).fetchall()
        if not rows:
            # Recherche en préfixe si aucun match exact
            rows = cur.execute(
                """
                SELECT e.id, e.lemma_tonal, e.pos, e.gloss_fr, e.semantic_notes
                FROM entries e
                WHERE lower(e.lemma_plain) LIKE ?
                LIMIT ?
                """,
                (f"{plain}%", limit),
            ).fetchall()
        if not rows:
            print(f"Aucun résultat bambara pour '{term}'.")
            return
        for r in rows:
            print(f"{normalize_nfc(r[1]):<20} ({r[2] or '?':<6}) — {r[3] or ''}")
            ex = cur.execute(
                "SELECT bambara_tonal, french FROM examples WHERE entry_id = ? LIMIT 2",
                (r[0],),
            ).fetchall()
            for b, f in ex:
                print(f"    ex: {normalize_nfc(b)}  →  {f or ''}")


def check_text(conn, text: str):
    nfc_text = normalize_nfc(text)
    nfc_changed = nfc_text != text
    tokens = tokenize(nfc_text)
    results = []
    counts = {"OK": 0, "OK_GRAM": 0, "TONE_MISMATCH": 0, "UNTONED": 0, "UNKNOWN": 0}

    for tok in tokens:
        # Ignore les élisions pures de 1-2 lettres avec apostrophe (b', y', k', n', t')
        if tok.endswith("'") and len(detone(tok[:-1])) == 1 and tok[:-1].lower() in {"b", "y", "k", "n", "t", "m", "d", "s", "f"}:
            counts["OK_GRAM"] += 1
            results.append({"token": tok, "status": "OK_GRAM", "note": "élision grammaticale"})
            continue

        candidates = strip_inflections(tok)
        matched = False
        best_mismatch = None

        for cand in candidates:
            cand_lower = normalize_nfc(cand).lower()
            plain_lower = detone(cand).lower()
            entries = query_by_plain(conn, plain_lower)
            if not entries:
                continue

            exact = [e for e in entries if e["tonal"].lower() == cand_lower]
            if exact:
                counts["OK"] += 1
                results.append({
                    "token": tok,
                    "status": "OK",
                    "matched_as": cand,
                    "entries": exact[:3],
                })
                matched = True
                break
            else:
                if best_mismatch is None:
                    best_mismatch = (cand, plain_lower, entries)

        if matched:
            continue

        if best_mismatch:
            cand, plain_lower, entries = best_mismatch
            if not has_tone(cand):
                if plain_lower in OPTIONAL_TONE_GRAM:
                    counts["OK_GRAM"] += 1
                    results.append({
                        "token": tok,
                        "status": "OK_GRAM",
                        "note": "mot grammatical à ton facultatif",
                        "candidates": entries[:3],
                    })
                else:
                    counts["UNTONED"] += 1
                    results.append({
                        "token": tok,
                        "status": "UNTONED",
                        "candidates": entries[:5],
                    })
            else:
                counts["TONE_MISMATCH"] += 1
                results.append({
                    "token": tok,
                    "status": "TONE_MISMATCH",
                    "candidates": entries[:5],
                })
        else:
            counts["UNKNOWN"] += 1
            results.append({"token": tok, "status": "UNKNOWN"})

    return {
        "nfc_normalized": not nfc_changed,
        "text_nfc": nfc_text,
        "summary": counts,
        "tokens": results,
    }


def main():
    parser = argparse.ArgumentParser(description="Vérificateur & lookup Bamadaba (Profil C CBR)")
    parser.add_argument("--db", default=DEFAULT_DB, help="Chemin vers bamadaba.sqlite")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_lookup = sub.add_parser("lookup", help="Rechercher un mot bambara ou français")
    p_lookup.add_argument("term", help="Mot à rechercher")
    p_lookup.add_argument("--fr", action="store_true", help="Rechercher dans les gloses françaises")
    p_lookup.add_argument("--limit", type=int, default=10)

    p_check = sub.add_parser("check", help="Vérifier une phrase ou un fichier bambara tonalisé")
    p_check.add_argument("text", nargs="?", help="Texte bambara à vérifier")
    p_check.add_argument("--file", help="Fichier texte à vérifier")
    p_check.add_argument("--json", action="store_true", help="Sortie JSON")

    p_norm = sub.add_parser("normalize", help="Normaliser un texte en Unicode NFC")
    p_norm.add_argument("text", help="Texte à normaliser")

    args = parser.parse_args()

    if args.cmd == "normalize":
        print(normalize_nfc(args.text))
        return

    if not os.path.exists(args.db):
        print(f"Erreur: base introuvable ({args.db})", file=sys.stderr)
        sys.exit(1)

    conn = sqlite3.connect(args.db)
    try:
        if args.cmd == "lookup":
            cmd_lookup(conn, args.term, args.fr, args.limit)
        elif args.cmd == "check":
            if args.file:
                with open(args.file, "r", encoding="utf-8") as f:
                    text = f.read()
            elif args.text:
                text = args.text
            else:
                text = sys.stdin.read()
            report = check_text(conn, text)
            if args.json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                s = report["summary"]
                print(f"NFC: {'OK' if report['nfc_normalized'] else 'CORRIGÉ'} | "
                      f"OK={s['OK']} GRAM={s['OK_GRAM']} UNTONED={s['UNTONED']} "
                      f"TONE_MISMATCH={s['TONE_MISMATCH']} UNKNOWN={s['UNKNOWN']}")
                for r in report["tokens"]:
                    st = r["status"]
                    if st in ("OK", "OK_GRAM"):
                        continue
                    cands = ", ".join(f"{c['tonal']} ({c['pos']}: {c['gloss_fr']})" for c in r.get("candidates", []))
                    print(f"  [{st}] {r['token']}" + (f"  →  {cands}" if cands else ""))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
