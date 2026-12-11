# Mod Basa Sunda — PUKEY GODDESS SHOT TRICK

Satu-satunya dokumen proyek (gabungan README, progres, dan glosarium lama). Diperbarui: 2026-12-11.

## 1. Status

**Progres total: 100%** (dialog diperiksa di file, belum dilihat di layar game)

| Langkah | Bobot | Selesai |
|---|---|---|
| Terjemahan 17 tabel ke Sunda | 60% | 60% |
| Script dan build | 15% | 15% |
| Sapu bersih sisa kata Indonesia | 10% | 10% |
| Pasang ke folder game | 5% | 5% |
| Uji di game: menu, setelan, kartu | 5% | 5% |
| Dialog: baca dan luweskan di file TSV | 5% | 5% |

| Bagian | Status |
|---|---|
| Terjemahan | Selesai: 17/17 tabel, 1.444/1.444 entri Basa Sunda, validator 0 error |
| Script | `selftest OK` |
| Build | `dist/Mod_Sunda_P.*`; dibongkar ulang dengan retoc: 1.444 baris cocok, bahasa lain tidak berubah |
| Terpasang | Ya, di `Content/Paks/~mods` (mod Indonesia lama dicopot dari sana) |
| Penghalusan dialog | Selesai (2026-12-11): seluruh dialog Femme, duel, jiwa, catatan, masa lalu, ending, trofi dibaca ulang; 603 baris diluweskan. Baris terpanjang tidak bertambah di tabel mana pun |
| Uji di game | **Sebagian** (2026-12-11, 1920×1080). Aman, `é` tampil, tidak ada teks terpotong: layar judul, 3 tab setelan, menu dalam game, info Jiwa Ambek, 4 kartu Muslihat Mabok, popup keluar. Teks kartu panjang mengecil otomatis |

Mod menimpa slot **Thailand** (`th`). English tetap ada. Di game: Settings > Language Settings > **Basa Sunda** (tombol bekas ไทย).

### Sisa pekerjaan
- [x] Cek menu, setelan, dan kartu yang sudah terbuka di game.
- [ ] Opsional: saat main, lihat dialog, Help, aturan, dan toko di layar. Kalau ada yang terpotong, perbaiki di TSV, build, pasang ulang.
- [ ] Idealnya dibaca penutur asli Sunda; terjemahan dibuat AI.

## 2. Pakai

Pasang: tutup game, jalankan `install_mod.bat`. Copot: `install_mod.bat --uninstall`. Bila folder `mods` di luar folder game: `install_mod.bat --game "D:\...\PUKEY_GODDESS_SHOT_TRICK"`. Setelah update game, pasang lagi bila mod tidak aktif.

Versi Indonesia lengkap dengan TSV-nya ada di branch `main` di GitHub; unduh mod-nya dari rilis `v1.0.0`.

## 3. Ubah teks dan build

Butuh Python 3 (di PC ini perintahnya `python`), plus `tools/retoc.exe` dan `tools/repak.exe`. Dari folder `mods`:

```
python scripts\validate_translations.py -v   # harus 0 ERROR
python scripts\selftest.py                   # harus "selftest OK"
python scripts\build_mod.py --strict         # default: replace slot th -> dist\Mod_Sunda_P.*
install_mod.bat
```

- `data/texts_master.json`: teks sumber (en, ja). Jangan diubah.
- `data/translations/<Tabel>.tsv`: terjemahan, sumber kebenaran. Format `KEY<TAB>teks`, baris baru ditulis `\n`.
- Setelan bahasa (nama mod, label tombol, kode kolom CSV): blok bahasa di `scripts/common.py`. Script lain sama dengan branch `main`.
- `source_assets/`: aset asli game, dasar suntikan. `build/` dan `dist/`: hasil otomatis.
- Lewat Excel: `export_csv.py` -> edit kolom `su` di `data/translations_review.csv` -> `import_csv.py`.

Aturan teks: pertahankan persis `{0}`, `[Straight]`, `[Strong]`, sensor `█`/`■`, jumlah `\n`, serta key dan urutannya (termasuk typo bawaan `EVE_000_CHOISE_*`). `SYS_05BTN_LNG_*` disalin apa adanya; tombolnya diganti oleh builder.

## 4. Gaya dan glosarium

Suara:
- **Femme** = `urang`, pemain = `manéh` (selalu pakai `é`), di semua tabel. "Kita berdua" = `urang duaan`. Manja, posesif, mengancam dengan manis. `Darling` tetap.
- **Pilihan jawaban pemain** = `kuring`.
- **UI, Help, kartu, aturan** = `anjeun`, netral dan ringkas.
- **Jiwa (Bar_Souls)**: umumnya `kuring/anjeun`; Wrath `aing/manéh`; Gluttony `urang/manéh` ("sobat"); Greed `Kami`; Miser `Aki`; Blessed `abdi`; Lust menyapa "sayang".
- **Catatan (Item) dan Past**: narator `urang`, pembaca `manéh`.

| Inggris | Sunda |
|---|---|
| Hell / Heaven / Hell's liquor | Naraka / Sawarga / arak Naraka |
| demon / goddess / soul | iblis / déwi / jiwa |
| Intoxication / Required / Max | tingkat mabok / Sarat Mabok / Mabok Maks. |
| Drunken Deception / Femme's Deception | Muslihat Mabok / Muslihat Femme |
| Check / Double-Fist / Cool Off | Pariksa / Tegukan Ganda / Tiiskeun Diri |
| Demon's Blessing / Bell of Confusion / Breakthrough | Berkah Iblis / Lonceng Kabingungan / Témbus |
| Heaven or Hell / Pukey Kiss / Resetting Shot | Sawarga atawa Naraka / Ciuman Utah / Tegukan Reset |
| Demon's Liver / Bad Buzz / Doping | Ati Iblis / Mabok Beurat / Doping |
| Lock In / Change / Accept / Discard | Konci Pilihan / Robah / Tarima / Piceun |
| round / match, showdown / turn | babak / duel / giliran |
| draw phase / hand | fase narik kartu / kartu di leungeun |
| House Special / coins / Lives | Khas Bar / koin / nyawa |
| Key / Sin / swallow | Konci / Dosa / teureuy |
| toast, cheers / hangover / Russian roulette | sulang / lieur urut mabok / rolet Rusia |
| liver / heart | ati / haté |
| "whoo" / "hee hee" | "huu" / "hihi" |
| Pride, Sloth, Lust, Wrath, Greed, Envy, Gluttony | Sombong, Kedul, Nafsu, Ambek, Sarakah, Sirik, Rakus |
| Lost / Cursed Soul | Jiwa Kasasar / Jiwa Nu Dikutuk |

Pilih kata yang luwes: `arak` (bukan "inuman keras"), `boga urang` (bukan "milik urang"; `milik` = nasib/rezeki), `moal` / `tara` / `teu kungsi` (bukan "tidak pernah" gaya Indonesia), `di alam nyata` (bukan "di kanyataan"), `embung` untuk menolak, `kitu`/`mah`/`téh`/`atuh`/`wé` seperlunya, `demi` untuk sulang, `sing béak dina sarénghap`. Intolerant Soul = `Jiwa Heureut Pikir`, Miser's Soul = `Jiwa Koret`.
Tetap: Pandemonium, Femme Soule, Overkill, ABV, nama minuman (kecuali Water = Cai), `Bleeeurgh`, `Rim de Lacent!`.
Hindari: `jalir` (pelacur; "nakal" = `bangor`), `ngégél` (menggigit; "menyegel" = `nyegel`), `banci` (benci = `ngéwa`), `lega` (luas; "lega" = `plong`).

## 5. Catatan teknis

- Unreal Engine 5.8, pak tidak terenkripsi. `retoc` dipakai dengan `--version UE5_7` dan terbukti cocok.
- Semua teks ada di 17 aset `/Game/Bacchus/Text/DA_LocalizeTextData_*`, bukan `.locres`. Blueprint dan EventScript hanya merujuk key.
- `.uexp`: byte `01 05`; int32 jumlah bahasa + FString tiap bahasa; int32 jumlah baris; tiap baris `00 05`, FString key, int32 jumlah nilai, FString nilai; penutup `00 00 00 00 c1 83 2a 9e`. FString: panjang > 0 ASCII, < 0 UTF-16LE, 0 kosong.
- Bila panjang `.uexp` berubah, `.uasset` ikut dipatch (SerialSize, SerialOffset, BulkDataStartOffset); lihat `uexp_codec.py`. Builder berhenti bila round-trip aset asli tidak identik.
- Bahasa: ja, en, zh-hans, zh-hant, ko, fr, de, pl, ru, pt-br, es, es-419, it, tr, th.
- **Slot ke-16 (`--mode add`) belum berhasil.** Grid menu 4x4 punya satu slot kosong, tetapi `retoc to-zen` membuang `.ini`, jadi baris `+SupportedLanguages` tidak sampai ke game. Builder kini mengemas ini ke pak terpisah plus snippet, tetapi `install_mod.py` tidak memasangnya dan jalur ini belum diuji. Ide uji: tambahkan isi snippet ke `%LOCALAPPDATA%\PUKEY_GODDESS_SHOT_TRICK\Saved\Config\Windows\Game.ini`.
- `DefaultGame.ini` dan hasil `--ini full` berisi konfigurasi internal game: jangan dibagikan (sudah masuk `.gitignore`). `--mode add` butuh file itu dari game sendiri.
