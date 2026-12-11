#!/usr/bin/env python3
"""Pasang/copot mod ke <game>\\PUKEY_GODDESS_SHOT_TRICK\\Content\\Paks\\~mods.

  py -3 scripts\\install_mod.py                  pasang (folder mods berada di dalam folder game)
  py -3 scripts\\install_mod.py --uninstall      copot
  py -3 scripts\\install_mod.py --game "D:\\SteamLibrary\\steamapps\\common\\PUKEY_GODDESS_SHOT_TRICK"
"""
import argparse
import shutil
import sys
from pathlib import Path

from common import MODS, MOD_NAME, OTHER_MOD_NAMES

EXTS = (".pak", ".utoc", ".ucas")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--game", help="folder game (default: folder induk dari 'mods')")
    ap.add_argument("--name", default=MOD_NAME)
    ap.add_argument("--root", default=str(MODS))
    args = ap.parse_args(argv)
    root = Path(args.root)
    game = Path(args.game) if args.game else root.parent
    paks = game / "PUKEY_GODDESS_SHOT_TRICK" / "Content" / "Paks"
    if not paks.is_dir():
        print("Folder game tidak ditemukan: %s" % paks)
        print('Pakai: --game "D:\\SteamLibrary\\steamapps\\common\\PUKEY_GODDESS_SHOT_TRICK"')
        return 1
    dest = paks / "~mods"
    if args.uninstall:
        n = 0
        for e in EXTS:
            f = dest / (args.name + e)
            if f.exists():
                f.unlink()
                n += 1
        print("Dicopot %d file dari %s" % (n, dest))
        return 0
    src = root / "dist"
    need = [src / (args.name + e) for e in (".utoc", ".ucas")]
    if not all(f.exists() for f in need):
        print("Belum ada hasil build di %s. Jalankan dulu: py -3 scripts\\build_mod.py" % src)
        return 1
    dest.mkdir(exist_ok=True)
    for old in OTHER_MOD_NAMES:
        for e in EXTS:
            f = dest / (old + e)
            if old != args.name and f.exists():
                f.unlink()
                print("Mod terjemahan lain dicopot: %s" % f.name)
    for e in EXTS:
        f = src / (args.name + e)
        if f.exists():
            shutil.copy2(f, dest / f.name)
            print("Disalin: %s" % f.name)
    print("Mod terpasang di %s" % dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
