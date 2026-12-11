# Drunken Goddess Reflux — Mod Basa Sunda

Terjemahan **Basa Sunda** tidak resmi untuk **Drunken Goddess Reflux** (*PUKEY GODDESS SHOT TRICK*).

Seluruh 1.444 entri teks (17 tabel) sudah diterjemahkan: menu, kartu, aturan, dialog, dan ending. Mod menimpa slot bahasa **Thailand (ไทย)**; English dan bahasa lain tidak berubah.

## Pilih versi

| Bahasa | Branch | Unduh |
|---|---|---|
| Bahasa Indonesia | [`main`](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/tree/main) | [Release v1.0.0](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/releases/tag/v1.0.0) |
| Basa Sunda | [`sunda`](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/tree/sunda) | [Release sunda-v1.0.0](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/releases/tag/sunda-v1.0.0) |

Pasang **salah satu saja**: keduanya menimpa teks yang sama.

## Pasang

1. Tutup game.
2. Unduh `Mod_Sunda_v1.0.0.zip` dari [rilis](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/releases/tag/sunda-v1.0.0).
3. Ekstrak ke folder instalasi game (Steam: klik kanan game > Manage > Browse local files). Hasil akhirnya:

   ```text
   <folder game>/PUKEY_GODDESS_SHOT_TRICK/Content/Paks/~mods/
   ├── Mod_Sunda_P.pak
   ├── Mod_Sunda_P.ucas
   └── Mod_Sunda_P.utoc
   ```

4. Bila ada file `Mod_Indonesia_P.*` di folder `~mods`, hapus.
5. Jalankan game, lalu pilih **Basa Sunda** di Settings > Language Settings (tombol bekas ไทย).

Ketiga file adalah satu paket: jangan dipisah atau diganti namanya. Bila mod tidak aktif setelah game diperbarui, pasang ulang; kalau tetap tidak aktif, mod perlu dibangun ulang.

**Copot:** tutup game, lalu hapus ketiga file `Mod_Sunda_P.*` dari `~mods`.

## Status

- [x] Semua teks diterjemahkan; dialog dibaca ulang dan diluweskan.
- [x] Layar judul, pengaturan, menu dalam game, dan sebagian kartu diperiksa di game (1920×1080): huruf `é` tampil, tidak ada teks terpotong.
- [ ] Dialog, Help, aturan, dan toko belum dilihat di layar game.
- [ ] Belum dibaca penutur asli. Masukan sangat diterima.

## Susunan repositori

| Folder / file | Isi |
|---|---|
| `dist/` | Mod siap pasang |
| `data/translations/` | Teks Basa Sunda, satu file TSV per tabel |
| `data/texts_master.json` | Teks sumber (Inggris dan Jepang) beserta key |
| `scripts/` | Alat validasi, build, pasang, ekspor/impor CSV |
| `source_assets/` | Tabel teks asli game, dasar penyuntikan |
| `tools/` | `retoc` 0.1.5 dan `repak` 0.2.3 (pihak ketiga, MIT) |
| `install_mod.bat` | Pemasang otomatis (butuh Python 3) |
| `progress.md` | Status, gaya bahasa, glosarium, dan catatan teknis |

Isi `scripts/` sama di kedua branch, kecuali blok bahasa di `scripts/common.py`.

## Ubah teks dan bangun sendiri

Butuh Windows dan Python 3; tidak perlu paket tambahan. Dari folder repositori:

```powershell
python scripts\validate_translations.py -v
python scripts\selftest.py
python scripts\build_mod.py --strict
.\install_mod.bat --game "D:\SteamLibrary\steamapps\common\PUKEY_GODDESS_SHOT_TRICK"
```

- Format TSV: `KEY<TAB>teks`; baris baru ditulis `\n`.
- Pertahankan `{0}`, `[Straight]`, `[Strong]`, sensor `█`/`■`, jumlah `\n`, dan semua key.
- Lewat Excel: `export_csv.py`, edit kolom `su` di `data/translations_review.csv`, lalu `import_csv.py`.
- `--mode add` (bahasa ke-16) masih eksperimental dan butuh `DefaultGame.ini` dari game Anda sendiri; file itu sengaja tidak disertakan.

## Lapor masalah

Ada typo, teks terpotong, atau kalimat kaku? Buka [Issue](https://github.com/kyoozix/drunken-goddess-reflux-mods-indonesia/issues) dengan lokasi/menu dan teksnya. Pastikan screenshot tidak memuat informasi pribadi.

## Lisensi

- Proyek komunitas tidak resmi, **tidak berafiliasi dengan atau didukung oleh** pengembang maupun penerbit game.
- Karya asli proyek ini: **All Rights Reserved**, lihat [`LICENSE`](LICENSE).
- Game, nama, teks asli, dan asetnya (termasuk isi `source_assets/`) tetap milik pemegang haknya.
- [`retoc`](https://github.com/trumank/retoc) dan [`repak`](https://github.com/trumank/repak) berlisensi MIT, lihat `tools/LICENSE-retoc.txt` dan `tools/LICENSE-repak.txt`.
