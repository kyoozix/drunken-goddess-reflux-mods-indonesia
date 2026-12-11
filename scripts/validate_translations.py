#!/usr/bin/env python3
"""Periksa data/translations/*.tsv terhadap texts_master.json.

ERROR  : key tidak dikenal, placeholder {0}/{n} tidak sama dengan teks Inggris.
PERINGATAN: jumlah baris baru (\\n) berbeda, blok sensor tidak dipertahankan, token [..] berbeda.
Exit code 1 jika ada ERROR.

  py -3 scripts\\validate_translations.py [-v]
"""
import argparse
import re
import sys
from pathlib import Path

from common import MODS, load_master, read_tsv

PH = re.compile(r"\{\d*\}")
BR = re.compile(r"\[[^\]\n]+\]")


def check(master, tr_by_table, verbose=False):
    errors, warns = [], []
    done = total = 0
    rows = []
    for name in sorted(master):
        en = {}
        for e in master[name]["entries"]:
            if e["key"] in en:
                errors.append("%s: key ganda di master: %s" % (name, e["key"]))
            en[e["key"]] = e["en"]
        tr = tr_by_table.get(name, {})
        for k in tr:
            if k not in en:
                errors.append("%s: key tidak dikenal: %s" % (name, k))
        d = 0
        for k, src in en.items():
            v = tr.get(k)
            if v is None or not v.strip():
                if not src.strip():
                    d += 1  # teks Inggris memang kosong: tidak perlu diterjemahkan
                continue
            d += 1
            if sorted(PH.findall(v)) != sorted(PH.findall(src)):
                errors.append("%s/%s: placeholder beda. EN=%s TR=%s" % (name, k, PH.findall(src), PH.findall(v)))
            if sorted(BR.findall(v)) != sorted(BR.findall(src)):
                warns.append("%s/%s: token [..] beda. EN=%s TR=%s" % (name, k, BR.findall(src), BR.findall(v)))
            if v.count("\n") != src.count("\n"):
                warns.append("%s/%s: jumlah baris baru EN=%d TR=%d" % (name, k, src.count("\n"), v.count("\n")))
            if "█" in src and "█" not in v:
                warns.append("%s/%s: blok sensor █ hilang" % (name, k))
        rows.append((name, d, len(en)))
        done += d
        total += len(en)
    return errors, warns, rows, done, total


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(MODS))
    ap.add_argument("-v", "--verbose", action="store_true", help="tampilkan semua peringatan")
    args = ap.parse_args(argv)
    root = Path(args.root)
    master = load_master(root)
    trs = {n: read_tsv(root / "data" / "translations" / (n + ".tsv")) for n in master}
    errors, warns, rows, done, total = check(master, trs)
    for name, d, n in rows:
        print("%-34s %4d / %-4d %s" % (name, d, n, "OK" if d == n else ""))
    print("Total: %d / %d diterjemahkan (%.1f%%)" % (done, total, 100.0 * done / max(total, 1)))
    for e in errors:
        print("ERROR: " + e)
    for w in (warns if args.verbose else warns[:20]):
        print("PERINGATAN: " + w)
    if not args.verbose and len(warns) > 20:
        print("... %d peringatan lain (pakai -v)" % (len(warns) - 20))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
