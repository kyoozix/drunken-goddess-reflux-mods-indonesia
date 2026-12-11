#!/usr/bin/env python3
"""Bangun mod terjemahan untuk PUKEY GODDESS SHOT TRICK.

Alur: source_assets (.uasset/.uexp asli) + data/translations/*.tsv
      -> build/legacy_P/ (aset hasil suntik) -> repak pack -> build/legacy_P.pak
      -> retoc to-zen -> dist/<nama>.utoc/.ucas/.pak  (lalu install_mod.bat)

Mode:
  replace (default)  timpa slot bahasa (--slot th = Thailand); pasti jalan tanpa ubah ini. Tombol bahasanya ikut diganti (LANG_NAME di common.py).
  add                EKSPERIMENTAL, belum terbukti di game: tambah bahasa ke-16 (kolom baru + tombol SYS_05BTN_LNG_150 + baris SupportedLanguages di ini).
                     retoc membuang file .ini, jadi ini dikemas terpisah (dist/<nama>_Config_P.pak lewat repak) dan
                     snippet-nya (dist/<nama>_SupportedLanguages.ini) harus ditambahkan manual ke Game.ini pemain.

Contoh:
  py -3 scripts\\build_mod.py
  py -3 scripts\\build_mod.py --mode add --ini full
  py -3 scripts\\build_mod.py --no-pack        (hanya tulis aset ke build/, tanpa retoc/repak)
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from common import (MODS, TEXT_REL, UI_TABLE, LNG_KEY_NEW, LANG_NAME, LANG_CODE, LNG_KEY_BY_CULTURE,
                    MOD_NAME, DEFAULT_SLOT, STEAM_LANGUAGE,
                    config_pak_name, snippet_name, load_master, read_tsv)
from uexp_codec import parse_uexp, build_uexp, patch_uasset

CONFIG_REL = Path("PUKEY_GODDESS_SHOT_TRICK/Config")


def find_tool(name, explicit, root):
    if explicit:
        return Path(explicit)
    for c in (root / "tools" / (name + ".exe"), root / "tools" / name):
        if c.exists():
            return c
    w = shutil.which(name)
    return Path(w) if w else None


def run(cmd):
    cmd = [str(c) for c in cmd]
    print("  $ " + " ".join('"%s"' % c if " " in c else c for c in cmd))
    subprocess.run(cmd, check=True)


def pack_config(repak, folder, tmp_pak, out_pak):
    """Kemas folder ini menjadi paket biasa (bukan IoStore). Coba pak V11 (sama dengan pak game), lalu tanpa opsi versi."""
    if tmp_pak.exists():
        tmp_pak.unlink()
    print("Pack config:")
    try:
        run([repak, "pack", "--version", "V11", "-v", folder])
    except subprocess.CalledProcessError:
        print("  repak menolak --version V11; ulangi tanpa opsi versi")
        if tmp_pak.exists():
            tmp_pak.unlink()
        run([repak, "pack", "-v", folder])
    if not tmp_pak.exists():
        raise SystemExit("repak tidak menghasilkan %s" % tmp_pak)
    shutil.copy2(tmp_pak, out_pak)


def inject(name, t, tr, args):
    """Ubah tabel t di tempat. Return jumlah entri yang belum diterjemahkan (pakai fallback Inggris)."""
    old = list(t.langs)
    en_i = old.index("en")
    miss = 0

    def tx(key):
        v = tr.get(key)
        return v if v is not None and v.strip() else None

    if args.mode == "add":
        if args.lang in old:
            raise SystemExit("Bahasa '%s' sudah ada di %s; pakai --mode replace." % (args.lang, name))
        t.langs.append(args.lang)
        for key, vals in t.rows:
            if len(vals) != len(old):
                raise SystemExit("%s:%s jumlah nilai %d != jumlah bahasa %d" % (name, key, len(vals), len(old)))
            v = tx(key)
            miss += v is None and bool(str(vals[en_i]).strip())
            vals.append(v if v is not None else vals[en_i])
        if name == UI_TABLE:
            if any(k == LNG_KEY_NEW for k, _ in t.rows):
                raise SystemExit("key %s sudah ada di tabel UI" % LNG_KEY_NEW)
            t.rows.append([LNG_KEY_NEW, [LANG_NAME] * len(t.langs)])
    else:
        if args.slot not in old:
            raise SystemExit("Slot '%s' tidak ada. Pilihan: %s" % (args.slot, ", ".join(old)))
        si = old.index(args.slot)
        for key, vals in t.rows:
            v = tx(key)
            if v is None:
                miss += bool(str(vals[en_i]).strip())
                if si != en_i:
                    vals[si] = vals[en_i]  # fallback ke Inggris, bukan bahasa slot asli
            else:
                vals[si] = v
        if name == UI_TABLE and not args.keep_button:
            lk = LNG_KEY_BY_CULTURE.get(args.slot)
            for key, vals in t.rows:
                if key == lk:
                    vals[:] = [LANG_NAME] * len(vals)
    return miss


def ini_text(src_bytes, mode, lang):
    """Kembalikan (teks ini baru, encoding) dengan baris SupportedLanguages untuk lang ditambahkan."""
    enc = "utf-16" if src_bytes[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    text = src_bytes.decode(enc)
    nl = "\r\n" if "\r\n" in text else "\n"
    ms = list(re.finditer(r"^\+SupportedLanguages=.*$", text, re.M))
    if not ms:
        raise SystemExit("DefaultGame.ini tidak punya baris +SupportedLanguages=")
    last = ms[-1].group(0).rstrip("\r")
    line = re.sub(r'CultureName="[^"]*"', 'CultureName="%s"' % lang, last)
    line = re.sub(r'"SYS_05BTN_LNG_\d+"', '"%s"' % LNG_KEY_NEW, line)
    line = re.sub(r'SteamLanguage="[^"]*"', 'SteamLanguage="%s"' % STEAM_LANGUAGE, line)
    if 'CultureName="%s"' % lang in text:
        raise SystemExit('ini sudah memuat CultureName="%s"' % lang)
    if mode == "layer":
        return "[/Script/Bacchus.BCS_DeveloperSettings_UserSettings]" + nl + line + nl, "utf-8"
    pos = ms[-1].start() + len(last)  # sebelum \r\n penutup baris terakhir
    return text[:pos] + nl + line + text[pos:], ("utf-16" if enc == "utf-16" else "utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(MODS), help="folder mods (default: folder induk scripts)")
    ap.add_argument("--mode", choices=["replace", "add"], default="replace")
    ap.add_argument("--slot", default=DEFAULT_SLOT, help="slot yang ditimpa pada mode replace (default %(default)s)")
    ap.add_argument("--lang", default=LANG_CODE, help="kode bahasa baru pada mode add")
    ap.add_argument("--keep-button", action="store_true", help="mode replace: jangan ganti nama tombol bahasa")
    ap.add_argument("--ini", choices=["none", "full", "layer"], default=None,
                    help="mode add: layer = WindowsGame.ini kecil berisi baris bahasa baru (default), full = salin DefaultGame.ini + baris itu. "
                         "Dikemas ke <nama>_Config_P.pak; baris yang sama juga disimpan sebagai snippet")
    ap.add_argument("--name", default=MOD_NAME, help="nama file mod (akhiran _P wajib)")
    ap.add_argument("--strict", action="store_true", help="gagal jika masih ada entri belum diterjemahkan")
    ap.add_argument("--no-pack", action="store_true", help="berhenti setelah menulis aset ke build/")
    ap.add_argument("--retoc"); ap.add_argument("--repak")
    ap.add_argument("--version", default="UE5_7", help="versi untuk retoc to-zen")
    args = ap.parse_args(argv)
    root = Path(args.root)
    ini_mode = args.ini or ("layer" if args.mode == "add" else "none")
    if args.mode == "replace" and ini_mode != "none":
        raise SystemExit("--ini hanya dipakai pada --mode add")

    master = load_master(root)
    src = root / "source_assets" / TEXT_REL
    build = root / "build"
    legacy = build / "legacy_P"
    config_dir = build / "config_P"
    snippet_path = build / "SupportedLanguages_snippet.ini"
    dist = root / "dist"
    if legacy.exists():
        shutil.rmtree(legacy)
    if config_dir.exists():
        shutil.rmtree(config_dir)
    if snippet_path.exists():
        snippet_path.unlink()
    out_text = legacy / TEXT_REL
    out_text.mkdir(parents=True)

    total_miss = total = 0
    print("Mode: %s%s" % (args.mode, " (slot %s)" % args.slot if args.mode == "replace" else " (bahasa %s)" % args.lang))
    for name in sorted(master):
        ua = (src / (name + ".uasset")).read_bytes()
        ux = (src / (name + ".uexp")).read_bytes()
        t = parse_uexp(ux)
        # Pengaman: parser/penulis harus mereproduksi file asli persis, dan patch uasset harus idempoten.
        if build_uexp(t) != ux:
            raise SystemExit("%s: round-trip .uexp tidak identik; berhenti." % name)
        if patch_uasset(ua, len(ux)) != ua:
            raise SystemExit("%s: patch .uasset tidak idempoten; offset tidak cocok, berhenti." % name)
        mkeys = [e["key"] for e in master[name]["entries"]]
        if [k for k, _ in t.rows] != mkeys:
            print("  PERINGATAN %s: urutan/jumlah key di aset berbeda dari texts_master.json" % name)
        tr = read_tsv(root / "data" / "translations" / (name + ".tsv"))
        miss = inject(name, t, tr, args)
        total_miss += miss
        total += len(t.rows)
        nux = build_uexp(t)
        (out_text / (name + ".uasset")).write_bytes(patch_uasset(ua, len(nux)))
        (out_text / (name + ".uexp")).write_bytes(nux)
        print("  %-34s %4d baris, belum diterjemahkan: %d" % (name, len(t.rows), miss))
    print("Total belum diterjemahkan: %d (memakai teks Inggris)" % total_miss)
    if args.strict and total_miss:
        raise SystemExit("--strict: masih ada entri belum diterjemahkan.")

    # File .ini TIDAK boleh ditaruh di legacy_P: retoc to-zen membuangnya (terbukti: .pak hasil retoc tetap 347 B,
    # bahasa ke-16 tidak muncul). Jadi ini dikemas terpisah di build/config_P (repak saja), dan baris yang sama
    # disimpan sebagai snippet (jalur cadangan manual lewat Saved\Config\Windows\Game.ini).
    if ini_mode != "none":
        ini_path = root / "source_assets" / "DefaultGame.ini"
        if not ini_path.exists():
            raise SystemExit("--mode add butuh %s (tidak disertakan di repositori; ekstrak dari game Anda sendiri)." % ini_path)
        src_ini = ini_path.read_bytes()
        text, enc = ini_text(src_ini, ini_mode, args.lang)
        rel = CONFIG_REL / ("DefaultGame.ini" if ini_mode == "full" else "Windows/WindowsGame.ini")
        dest = config_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(text.encode(enc))
        snip, _ = ini_text(src_ini, "layer", args.lang)
        snippet_path.write_bytes(snip.encode("utf-8"))
        print("Ini: %s (%s)" % (rel.as_posix(), ini_mode))

    if args.no_pack:
        print("--no-pack: aset ada di %s" % legacy)
        return 0
    repak = find_tool("repak", args.repak, root)
    retoc = find_tool("retoc", args.retoc, root)
    if not repak or not retoc:
        raise SystemExit("repak.exe / retoc.exe tidak ditemukan. Taruh di %s atau pakai --repak/--retoc." % (root / "tools"))
    dist.mkdir(exist_ok=True)
    cfg_name = config_pak_name(args.name)
    for pat in (args.name + ".*", cfg_name + ".*", snippet_name(args.name)):
        for f in dist.glob(pat):
            f.unlink()
    pak = build / "legacy_P.pak"
    if pak.exists():
        pak.unlink()
    print("Pack:")
    run([repak, "pack", "-v", legacy])  # hasil: build/legacy_P.pak
    if not pak.exists():
        raise SystemExit("repak tidak menghasilkan %s" % pak)
    run([retoc, "to-zen", pak, dist / (args.name + ".utoc"), "--version", args.version])
    made = sorted(p.name for p in dist.glob(args.name + ".*"))
    if not any(n.endswith(".ucas") for n in made):
        raise SystemExit("retoc tidak menghasilkan .ucas; cek output di atas.")
    if ini_mode != "none":
        pack_config(repak, config_dir, build / "config_P.pak", dist / (cfg_name + ".pak"))
        shutil.copy2(snippet_path, dist / snippet_name(args.name))
    print("Hasil di %s: %s" % (dist, ", ".join(sorted(p.name for p in dist.iterdir()))))
    print("Selesai. Tutup game, lalu jalankan install_mod.bat untuk memasang.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
