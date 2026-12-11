#!/usr/bin/env python3
"""Ekspor teks untuk diterjemahkan.

  py -3 scripts\\export_csv.py            -> data/translations_review.csv (table,key,en,<kode bahasa>,ja) untuk Excel/Google Sheets
  py -3 scripts\\export_csv.py --work     -> data/work/<Tabel>.tsv berisi key<TAB>en untuk entri yang BELUM diterjemahkan
  py -3 scripts\\export_csv.py --work --all   -> sama, tetapi semua entri
"""
import argparse
import csv
import sys
from pathlib import Path

from common import LANG_CODE, MODS, load_master, read_tsv, write_tsv


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(MODS))
    ap.add_argument("--work", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root)
    master = load_master(root)
    if args.work:
        wd = root / "data" / "work"
        n = 0
        for name in sorted(master):
            tr = read_tsv(root / "data" / "translations" / (name + ".tsv"))
            pairs = [(e["key"], e["en"]) for e in master[name]["entries"]
                     if e["en"].strip() and (args.all or not tr.get(e["key"], "").strip())]
            f = wd / (name + ".tsv")
            if pairs:
                write_tsv(f, pairs)
                n += len(pairs)
            elif f.exists():
                f.unlink()
        print("Ditulis ke %s: %d entri" % (wd, n))
        return 0
    out = root / "data" / "translations_review.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["table", "key", "en", LANG_CODE, "ja"])
        for name in sorted(master):
            tr = read_tsv(root / "data" / "translations" / (name + ".tsv"))
            for e in master[name]["entries"]:
                w.writerow([name, e["key"], e["en"], tr.get(e["key"], ""), e.get("ja", "")])
    print("Ditulis: %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
