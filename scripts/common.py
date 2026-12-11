"""Util bersama (hanya stdlib)."""
import json
from pathlib import Path

MODS = Path(__file__).resolve().parent.parent
TABLE_PREFIX = "DA_LocalizeTextData_"
UI_TABLE = "DA_LocalizeTextData_UI"
TEXT_REL = Path("PUKEY_GODDESS_SHOT_TRICK/Content/Bacchus/Text")

# Tombol bahasa di menu Settings: SYS_05BTN_LNG_000..140 = 15 bahasa. Bahasa ke-16 = 150.
LNG_KEY_NEW = "SYS_05BTN_LNG_150"

# --- Bahasa mod. Hanya blok ini yang berbeda antara branch main (Indonesia) dan sunda. ---
LANG_CODE = "id"                  # juga nama kolom di translations_review.csv
LANG_NAME = "Bahasa Indonesia"  # label tombol bahasa di Settings
STEAM_LANGUAGE = "indonesian"

MOD_NAME = "Mod_Indonesia_P"          # akhiran _P wajib
OTHER_MOD_NAMES = ("Mod_Sunda_P",)  # mod lain yang menimpa tabel yang sama; dicopot installer
# --- akhir blok bahasa ---
DEFAULT_SLOT = "th"               # slot bahasa yang ditimpa (English tetap ada)

# Section ini tempat daftar +SupportedLanguages (lihat DefaultGame.ini game).
SECTION_USER = "[/Script/Bacchus.BCS_DeveloperSettings_UserSettings]"


def _base(name):
    return name[:-2] if name.endswith("_P") else name


def config_pak_name(name):
    """Paket kecil berisi ini (dibuat dengan repak saja, tanpa retoc, karena retoc membuang file .ini)."""
    return _base(name) + "_Config_P"


def snippet_name(name):
    """File di dist/ berisi section + baris SupportedLanguages untuk Saved\\Config\\Windows\\Game.ini pemain."""
    return _base(name) + "_SupportedLanguages.ini"


LNG_KEY_BY_CULTURE = {
    "en": "SYS_05BTN_LNG_000", "ja": "SYS_05BTN_LNG_010", "zh-hans": "SYS_05BTN_LNG_020",
    "zh-hant": "SYS_05BTN_LNG_030", "ko": "SYS_05BTN_LNG_040", "ru": "SYS_05BTN_LNG_050",
    "fr": "SYS_05BTN_LNG_060", "de": "SYS_05BTN_LNG_070", "es": "SYS_05BTN_LNG_080",
    "es-419": "SYS_05BTN_LNG_090", "it": "SYS_05BTN_LNG_100", "pt-br": "SYS_05BTN_LNG_110",
    "pl": "SYS_05BTN_LNG_120", "tr": "SYS_05BTN_LNG_130", "th": "SYS_05BTN_LNG_140",
}


def esc(s):
    """Teks -> satu baris TSV: backslash -> \\\\, newline -> \\n, tab -> \\t."""
    return s.replace("\\", "\\\\").replace("\r\n", "\n").replace("\n", "\\n").replace("\t", "\\t")


def unesc(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            n = s[i + 1]
            out.append({"n": "\n", "t": "\t", "\\": "\\"}.get(n, "\\" + n))
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def read_tsv(path):
    """key<TAB>teks (escaped). Baris kosong dan baris berawalan # diabaikan. Return dict berurutan."""
    d = {}
    path = Path(path)
    if not path.exists():
        return d
    for line in path.read_text(encoding="utf-8-sig").split("\n"):
        line = line.rstrip("\r")
        if not line.strip() or line.startswith("#"):
            continue
        key, _, val = line.partition("\t")
        d[key] = unesc(val)
    return d


def write_tsv(path, pairs):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join("%s\t%s\n" % (k, esc(v)) for k, v in pairs), encoding="utf-8", newline="\n")


def load_master(root=MODS):
    return json.loads((Path(root) / "data" / "texts_master.json").read_text(encoding="utf-8"))
