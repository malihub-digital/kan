#!/usr/bin/env python3
"""Compile data/noms_propres.tsv into build/noms_propres.sqlite with NFC normalization and FTS5."""

from __future__ import annotations

import csv
import sqlite3
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TSV_PATH = ROOT / "data" / "noms_propres.tsv"
DB_PATH = ROOT / "build" / "noms_propres.sqlite"

REQUIRED_COLUMNS = ["fr", "bambara_latin", "nko", "categorie", "sous_categorie", "notes"]


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text.strip())


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def build() -> None:
    if not TSV_PATH.exists():
        raise FileNotFoundError(f"Source TSV not found: {TSV_PATH}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE noms_propres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fr TEXT NOT NULL,
            fr_norm TEXT NOT NULL,
            bambara_latin TEXT NOT NULL,
            bambara_norm TEXT NOT NULL,
            nko TEXT NOT NULL,
            nko_wrapped TEXT NOT NULL,
            categorie TEXT NOT NULL,
            sous_categorie TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT ''
        );

        CREATE INDEX idx_fr_norm ON noms_propres(fr_norm);
        CREATE INDEX idx_bambara_norm ON noms_propres(bambara_norm);
        CREATE INDEX idx_nko ON noms_propres(nko);
        CREATE INDEX idx_categorie ON noms_propres(categorie, sous_categorie);

        CREATE VIRTUAL TABLE noms_propres_fts USING fts5(
            fr,
            fr_norm,
            bambara_latin,
            bambara_norm,
            nko,
            categorie,
            sous_categorie,
            notes,
            content='noms_propres',
            content_rowid='id'
        );
        """
    )

    seen_keys: set[tuple[str, str]] = set()
    inserted = 0
    skipped = 0

    with TSV_PATH.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != REQUIRED_COLUMNS:
            raise ValueError(
                f"Expected columns {REQUIRED_COLUMNS}, got {reader.fieldnames}"
            )

        for row in reader:
            fr = nfc(row["fr"])
            bam = nfc(row["bambara_latin"])
            nko = nfc(row["nko"])
            cat = nfc(row["categorie"])
            sub = nfc(row["sous_categorie"])
            notes = nfc(row["notes"])

            if not fr:
                continue

            key = (strip_accents(fr), cat)
            if key in seen_keys:
                skipped += 1
                continue
            seen_keys.add(key)

            nko_wrapped = f"'{nko}'" if nko else ""

            cur.execute(
                """
                INSERT INTO noms_propres (
                    fr, fr_norm, bambara_latin, bambara_norm,
                    nko, nko_wrapped, categorie, sous_categorie, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fr,
                    strip_accents(fr),
                    bam,
                    strip_accents(bam),
                    nko,
                    nko_wrapped,
                    cat,
                    sub,
                    notes,
                ),
            )
            inserted += 1

    cur.execute("INSERT INTO noms_propres_fts(noms_propres_fts) VALUES('rebuild');")
    conn.commit()
    conn.close()

    size_kb = DB_PATH.stat().st_size / 1024
    print(f"Built {DB_PATH} ({size_kb:.1f} KB): {inserted} entries ({skipped} duplicates skipped).")


if __name__ == "__main__":
    build()
