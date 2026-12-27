#!/usr/bin/env python3
"""CLI lookup tool for the French / Bambara Latin (Profil C) / N'Ko proper nouns database."""

from __future__ import annotations

import argparse
import json
import sqlite3
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "build" / "noms_propres.sqlite"


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower().strip())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def main() -> None:
    parser = argparse.ArgumentParser(description="Search the proper nouns database.")
    parser.add_argument("query", nargs="?", default="", help="Search term (FR, Bambara, or N'Ko)")
    parser.add_argument("--categorie", "-c", help="Filter by categorie (lieu, personne, organisation, institution, marque)")
    parser.add_argument("--sous-categorie", "-s", help="Filter by sous_categorie")
    parser.add_argument("--wrap", "-w", action="store_true", help="Display N'Ko wrapped in '...' (single quotes)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--stats", action="store_true", help="Show database statistics")
    parser.add_argument("--limit", "-n", type=int, default=20, help="Max results (default: 20)")
    args = parser.parse_args()

    if not DB_PATH.exists():
        raise SystemExit(f"Database not found at {DB_PATH}. Run scripts/build_db.py first.")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    if args.stats:
        total = cur.execute("SELECT COUNT(*) FROM noms_propres").fetchone()[0]
        print(f"Total entries: {total}")
        for row in cur.execute(
            "SELECT categorie, sous_categorie, COUNT(*) AS cnt "
            "FROM noms_propres GROUP BY categorie, sous_categorie ORDER BY categorie, cnt DESC"
        ):
            print(f"  {row['categorie']:14s} / {row['sous_categorie']:18s} : {row['cnt']}")
        return

    where = []
    params: list[object] = []

    if args.query:
        q_norm = f"%{strip_accents(args.query)}%"
        q_raw = f"%{unicodedata.normalize('NFC', args.query.strip())}%"
        where.append("(fr_norm LIKE ? OR bambara_norm LIKE ? OR nko LIKE ? OR notes LIKE ?)")
        params.extend([q_norm, q_norm, q_raw, q_raw])

    if args.categorie:
        where.append("categorie = ?")
        params.append(args.categorie)

    if args.sous_categorie:
        where.append("sous_categorie = ?")
        params.append(args.sous_categorie)

    sql = "SELECT fr, bambara_latin, nko, nko_wrapped, categorie, sous_categorie, notes FROM noms_propres"
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY fr LIMIT ?"
    params.append(args.limit)

    rows = [dict(r) for r in cur.execute(sql, params).fetchall()]
    conn.close()

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return

    if not rows:
        print("Aucun résultat.")
        return

    for r in rows:
        nko_disp = r["nko_wrapped"] if args.wrap else r["nko"]
        note_str = f" — {r['notes']}" if r["notes"] else ""
        print(f"{r['fr']} | {r['bambara_latin']} | {nko_disp} [{r['categorie']}/{r['sous_categorie']}]{note_str}")


if __name__ == "__main__":
    main()
