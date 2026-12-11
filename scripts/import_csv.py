#!/usr/bin/env python3
"""Impor kolom terjemahan (nama kolom = LANG_CODE di common.py) dari CSV hasil edit (Excel/Sheets) ke data/translations/<Tabel>.tsv.

  py -3 scripts\\import_csv.py [data\\translations_review.csv]

Kolom wajib: table, key, dan kolom terjemahan. Sel kosong tidak menimpa terjemahan yang sudah ada.
"""
import argparse
import csv
import sys
from pathlib import Path

from common import LANG_CODE, MODS, load_master, read_tsv, write_tsv


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--root", default=str(MODS))
    args = ap.parse_args(argv)
    root = Path(args.root)
    src = Path(args.csv) if args.csv else root / "data" / "translations_review.csv"
    master = load_master(root)
    updates = {}
    with src.open(encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            v = (row.get(LANG_CODE) or "").replace("\r\n", "\n").replace("\\n", "\n")
            if v.strip():
                updates.setdefault(row["table"], {})[row["key"]] = v
    changed = 0
    for name, ups in updates.items():
        if name not in master:
            print("Lewati tabel tidak dikenal: %s" % name)
            continue
        keys = [e["key"] for e in master[name]["entries"]]
        tr = read_tsv(root / "data" / "translations" / (name + ".tsv"))
        for k, v in ups.items():
            if k not in keys:
                print("Lewati key tidak dikenal: %s / %s" % (name, k))
            elif tr.get(k) != v:
                tr[k] = v
                changed += 1
        write_tsv(root / "data" / "translations" / (name + ".tsv"), [(k, tr[k]) for k in keys if k in tr])
    print("Selesai: %d terjemahan diperbarui." % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
