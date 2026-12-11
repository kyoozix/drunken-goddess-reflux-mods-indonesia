"""Codec untuk DA_LocalizeTextData_*.uexp / .uasset (PUKEY GODDESS SHOT TRICK).

Format (hasil reverse-engineering, lihat progres.md bagian 2.C):
  uint8 1, uint8 5
  int32 num_langs, num_langs x FString
  int32 num_rows, tiap baris: uint8 0, uint8 5, FString key, int32 num_vals, num_vals x FString
  trailer 8 byte: 00 00 00 00 c1 83 2a 9e

FString: int32 len > 0 -> ASCII + null, len < 0 -> UTF-16LE + null, len == 0 -> kosong.
String yang tidak diubah ditulis ulang dengan byte aslinya, jadi round-trip selalu identik.
"""
import struct

TRAILER = bytes.fromhex("00000000c1832a9e")


class S(str):
    """str yang mengingat byte aslinya (raw) agar penulisan ulang identik."""
    raw = None


class Table:
    def __init__(self, langs, rows):
        self.langs = langs  # list[str]
        self.rows = rows    # list[[key, [values...]]]


def _rd_fstr(b, p):
    start = p
    (n,) = struct.unpack_from("<i", b, p)
    p += 4
    if n == 0:
        text = ""
    elif n > 0:
        raw = b[p:p + n]
        if len(raw) != n or raw[-1] != 0:
            raise ValueError("FString ASCII rusak di offset %d" % start)
        text = raw[:-1].decode("latin-1")
        p += n
    else:
        n = -n
        raw = b[p:p + 2 * n]
        if len(raw) != 2 * n or raw[-2:] != b"\0\0":
            raise ValueError("FString UTF-16 rusak di offset %d" % start)
        text = raw[:-2].decode("utf-16-le")
        p += 2 * n
    s = S(text)
    s.raw = bytes(b[start:p])
    return s, p


def _wr_fstr(s):
    raw = getattr(s, "raw", None)
    if raw is not None:
        return raw
    if s == "":
        return struct.pack("<i", 0)
    if all(ord(c) < 0x80 for c in s):
        e = s.encode("ascii") + b"\0"
        return struct.pack("<i", len(e)) + e
    e = s.encode("utf-16-le") + b"\0\0"
    return struct.pack("<i", -(len(e) // 2)) + e


def parse_uexp(b):
    b = bytes(b)
    if b[-8:] != TRAILER:
        raise ValueError("trailer .uexp tidak cocok (bukan tabel lokalisasi?)")
    body = b[:-8]
    if body[:2] != b"\x01\x05":
        raise ValueError("header .uexp bukan 01 05")
    p = 2
    (nl,) = struct.unpack_from("<i", body, p)
    p += 4
    langs = []
    for _ in range(nl):
        s, p = _rd_fstr(body, p)
        langs.append(s)
    (nr,) = struct.unpack_from("<i", body, p)
    p += 4
    rows = []
    for _ in range(nr):
        if body[p:p + 2] != b"\x00\x05":
            raise ValueError("awalan baris tidak cocok di offset %d" % p)
        p += 2
        key, p = _rd_fstr(body, p)
        (nv,) = struct.unpack_from("<i", body, p)
        p += 4
        vals = []
        for _ in range(nv):
            v, p = _rd_fstr(body, p)
            vals.append(v)
        rows.append([key, vals])
    if p != len(body):
        raise ValueError("ada %d byte sisa setelah baris terakhir" % (len(body) - p))
    return Table(langs, rows)


def build_uexp(t):
    out = bytearray(b"\x01\x05")
    out += struct.pack("<i", len(t.langs))
    for l in t.langs:
        out += _wr_fstr(l)
    out += struct.pack("<i", len(t.rows))
    for key, vals in t.rows:
        out += b"\x00\x05" + _wr_fstr(key) + struct.pack("<i", len(vals))
        for v in vals:
            out += _wr_fstr(v)
    out += TRAILER
    return bytes(out)


def patch_uasset(ua, uexp_len):
    """Perbarui SerialSize, SerialOffset, BulkDataStartOffset sesuai panjang .uexp baru."""
    ua = bytearray(ua)
    (flen,) = struct.unpack_from("<i", ua, 0x34)
    off = 0x38 + flen
    if not (0 <= off <= len(ua) - 152):
        raise ValueError("layout .uasset tidak dikenali (offset %d)" % off)
    (exp_off,) = struct.unpack_from("<I", ua, off + 32)
    if exp_off + 44 > len(ua):
        raise ValueError("offset export di .uasset di luar batas (%d)" % exp_off)
    struct.pack_into("<qq", ua, exp_off + 28, uexp_len - 4, len(ua))
    struct.pack_into("<q", ua, off + 144, len(ua) + uexp_len - 4)
    return bytes(ua)
