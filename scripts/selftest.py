#!/usr/bin/env python3
"""Uji mandiri dengan aset sintetis (tidak butuh game/retoc/repak):  py -3 scripts\\selftest.py"""
import json
import struct
import sys
import tempfile
from pathlib import Path

import build_mod
import export_csv
import import_csv
import validate_translations
from common import LANG_CODE, LANG_NAME, STEAM_LANGUAGE, TEXT_REL, UI_TABLE, LNG_KEY_NEW, read_tsv, write_tsv, esc, unesc
from uexp_codec import parse_uexp, build_uexp, patch_uasset, _wr_fstr, TRAILER

LANGS = ["ja", "en", "zh-hans", "zh-hant", "ko", "fr", "de", "pl", "ru", "pt-br", "es", "es-419", "it", "tr", "th"]
INI = ('[/Script/Bacchus.BCS_DeveloperSettings_UserSettings]\r\n'
       '+SupportedLanguages=(CultureName="ja",DisplayName=LOCTABLE("DA_LocalizeTextData_UI", "SYS_05BTN_LNG_010"),SteamLanguage="japanese")\r\n'
       '+SupportedLanguages=(CultureName="th",DisplayName=LOCTABLE("DA_LocalizeTextData_UI", "SYS_05BTN_LNG_140"),SteamLanguage="thai")\r\n'
       '\r\n[/Script/Other]\r\nX=1\r\n')


def fs(s):
    return _wr_fstr(s)


def make_uexp(rows):
    out = bytearray(b"\x01\x05" + struct.pack("<i", len(LANGS)))
    for l in LANGS:
        out += fs(l)
    out += struct.pack("<i", len(rows))
    for key, vals in rows:
        out += b"\x00\x05" + fs(key) + struct.pack("<i", len(vals))
        for v in vals:
            out += fs(v)
    return bytes(out) + TRAILER


def make_uasset(uexp_len):
    ua = bytearray(0x38 + 8 + 300)
    struct.pack_into("<i", ua, 0x34, 8)
    off = 0x40
    struct.pack_into("<I", ua, off + 32, off + 200)
    return patch_uasset(bytes(ua), uexp_len)


def vals(en, ja="ja-text"):
    v = [en] * len(LANGS)
    v[0] = ja
    return v


def setup(root):
    tables = {
        "DA_LocalizeTextData_Test": [
            ("K_001", vals("Hello, darling.\nHow are you?", "こんにちは")),
            ("K_002", vals("Pay {0} coins")),
            ("K_003", vals("")),
            ("K_004", vals("k█lled by Femme")),
        ],
        UI_TABLE: [
            ("SYS_05BTN_LNG_000", vals("English", "English")),
            ("SYS_05BTN_LNG_010", vals("日本語", "日本語")),
            ("SYS_05BTN_SET_052", vals("Back")),
        ],
    }
    master = {}
    for name, rows in tables.items():
        ux = make_uexp(rows)
        d = root / "source_assets" / TEXT_REL
        d.mkdir(parents=True, exist_ok=True)
        (d / (name + ".uexp")).write_bytes(ux)
        (d / (name + ".uasset")).write_bytes(make_uasset(len(ux)))
        master[name] = {"langs": LANGS, "entries": [{"key": k, "en": v[1], "ja": v[0]} for k, v in rows]}
    (root / "data").mkdir(exist_ok=True)
    (root / "data" / "texts_master.json").write_text(json.dumps(master, ensure_ascii=False), encoding="utf-8")
    (root / "source_assets" / "DefaultGame.ini").write_bytes(INI.encode("utf-8"))
    return tables


def main():
    # 1. esc/unesc
    s = "a\nb\\n\tc\\"
    assert unesc(esc(s)) == s, "esc/unesc"
    # 2. codec round-trip + ASCII/UTF-16/kosong
    rows = [("A", ["abc", "", "日本", "café"])]
    ux = make_uexp(rows)
    t = parse_uexp(ux)
    assert build_uexp(t) == ux, "round-trip"
    t.rows[0][1][0] = "baru"  # plain str -> dienkode ulang
    t.rows[0][1][3] = "kafe …"
    t2 = parse_uexp(build_uexp(t))
    assert [str(x) for x in t2.rows[0][1]] == ["baru", "", "日本", "kafe …"]
    ua = make_uasset(len(ux))
    assert patch_uasset(ua, len(ux)) == ua, "patch idempoten"
    ua2 = patch_uasset(ua, len(ux) + 50)
    off = 0x40
    (exp_off,) = struct.unpack_from("<I", ua2, off + 32)
    ss, so = struct.unpack_from("<qq", ua2, exp_off + 28)
    (bd,) = struct.unpack_from("<q", ua2, off + 144)
    assert (ss, so, bd) == (len(ux) + 50 - 4, len(ua2), len(ua2) + len(ux) + 50 - 4), "nilai patch"
    for bad in (ux[:-1], b"\x02\x05" + ux[2:]):
        try:
            parse_uexp(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("parse harus gagal pada data rusak")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        setup(root)
        tdir = root / "data" / "translations"
        write_tsv(tdir / "DA_LocalizeTextData_Test.tsv", [
            ("K_001", "Halo, sayang.\nApa kabar?"), ("K_002", "Bayar {0} koin"), ("K_004", "dibu█uh Femme")])
        write_tsv(tdir / (UI_TABLE + ".tsv"), [("SYS_05BTN_SET_052", "Kembali")])
        # 3. validator
        errs, warns, rows_, done, total = validate_translations.check(
            validate_translations.load_master(root),
            {n: read_tsv(tdir / (n + ".tsv")) for n in ("DA_LocalizeTextData_Test", UI_TABLE)})
        assert not errs and done == 5 and total == 7, (errs, done, total)
        bad = {"DA_LocalizeTextData_Test": {"K_002": "Bayar koin", "NOPE": "x"}}
        errs, *_ = validate_translations.check(validate_translations.load_master(root), bad)
        assert len(errs) == 2, errs
        # 4. build mode replace
        assert build_mod.main(["--root", str(root), "--no-pack", "--slot", "en"]) == 0
        lg = root / "build" / "legacy_P" / TEXT_REL
        t = parse_uexp((lg / "DA_LocalizeTextData_Test.uexp").read_bytes())
        en_i = t.langs.index("en")
        assert str(t.rows[0][1][en_i]) == "Halo, sayang.\nApa kabar?"
        assert str(t.rows[2][1][en_i]) == "" and len(t.langs) == 15
        ui = parse_uexp((lg / (UI_TABLE + ".uexp")).read_bytes())
        assert str(ui.rows[0][1][3]) == LANG_NAME, "tombol slot en diganti"
        assert str(ui.rows[1][1][1]) == "日本語", "tombol lain utuh"
        ua_new = (lg / (UI_TABLE + ".uasset")).read_bytes()
        assert patch_uasset(ua_new, len((lg / (UI_TABLE + ".uexp")).read_bytes())) == ua_new
        # 5. build mode add + ini full
        assert build_mod.main(["--root", str(root), "--no-pack", "--mode", "add", "--ini", "full"]) == 0
        t = parse_uexp((lg / "DA_LocalizeTextData_Test.uexp").read_bytes())
        assert t.langs[-1] == LANG_CODE and len(t.langs) == 16
        assert [str(r[1][-1]) for r in t.rows] == ["Halo, sayang.\nApa kabar?", "Bayar {0} koin", "", "dibu█uh Femme"]
        ui = parse_uexp((lg / (UI_TABLE + ".uexp")).read_bytes())
        assert ui.rows[-1][0] == LNG_KEY_NEW and [str(v) for v in ui.rows[-1][1]] == [LANG_NAME] * 16
        assert all(len(r[1]) == 16 for r in ui.rows)
        assert str(ui.rows[0][1][-1]) == "English", "fallback en untuk entri belum diterjemahkan"
        ini = (root / "build" / "config_P" / "PUKEY_GODDESS_SHOT_TRICK/Config/DefaultGame.ini").read_bytes().decode("utf-8")
        assert ('+SupportedLanguages=(CultureName="%s",DisplayName=LOCTABLE("DA_LocalizeTextData_UI", '
                '"SYS_05BTN_LNG_150"),SteamLanguage="%s")' % (LANG_CODE, STEAM_LANGUAGE)) in ini
        assert ini.index('CultureName="th"') < ini.index('CultureName="%s"' % LANG_CODE) < ini.index("[/Script/Other]")
        assert "\r\n" in ini and "\n" not in ini.replace("\r\n", ""), "gaya newline CRLF dipertahankan"
        # 6. ini layer
        assert build_mod.main(["--root", str(root), "--no-pack", "--mode", "add", "--ini", "layer"]) == 0
        lay = (root / "build" / "config_P" / "PUKEY_GODDESS_SHOT_TRICK/Config/Windows/WindowsGame.ini").read_text(encoding="utf-8")
        assert lay.count("+SupportedLanguages=") == 1 and lay.startswith("[/Script/Bacchus.")
        # 7. strict gagal bila ada yang belum diterjemahkan
        try:
            build_mod.main(["--root", str(root), "--no-pack", "--strict"])
        except SystemExit:
            pass
        else:
            raise AssertionError("--strict harus gagal")
        # 8. export / import CSV + work files
        export_csv.main(["--root", str(root)])
        csv_path = root / "data" / "translations_review.csv"
        text = csv_path.read_text(encoding="utf-8-sig").replace('"Halo, sayang.\nApa kabar?"', '"Halo, sayang.\nApa kabarmu?"')
        csv_path.write_text(text, encoding="utf-8-sig")
        import_csv.main(["--root", str(root)])
        assert read_tsv(tdir / "DA_LocalizeTextData_Test.tsv")["K_001"] == "Halo, sayang.\nApa kabarmu?"
        export_csv.main(["--root", str(root), "--work"])
        work = read_tsv(root / "data" / "work" / "DA_LocalizeTextData_Test.tsv")
        assert work == {}, work  # K_003 (en kosong) tidak perlu diterjemahkan
    print("selftest OK")


if __name__ == "__main__":
    sys.exit(main())
