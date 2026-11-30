# 💰 KeuanganKu

Pencatat pemasukan dan pengeluaran harian lewat terminal, lengkap dengan laporan bulanan per kategori. Ditulis dengan Python murni, tanpa library tambahan.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## ✨ Fitur

- Catat pemasukan dan pengeluaran dengan kategori, catatan, dan tanggal
- Laporan bulanan: total masuk, total keluar, selisih (surplus/defisit)
- Rincian per kategori lengkap dengan persentase dan grafik batang
- Lihat saldo keseluruhan
- Hapus transaksi yang salah catat
- Ekspor ke CSV (bisa dibuka di Excel / Google Sheets)
- Data tersimpan otomatis ke file JSON

## 📦 Instalasi

Butuh Python 3.9 atau lebih baru.

```bash
git clone https://github.com/RHAMASAJA86/keuanganku.git
cd keuanganku
python -m keuanganku --help
```

## 🚀 Cara Pakai

```bash
# Catat pemasukan & pengeluaran (tanggal default: hari ini)
python -m keuanganku masuk 5000000 -k gaji
python -m keuanganku keluar 25000 -k makan -c "Nasi goreng"
python -m keuanganku keluar 150.000 -k transport -t 2026-11-05

# Lihat daftar transaksi
python -m keuanganku daftar                 # bulan ini
python -m keuanganku daftar -b 2026-10      # bulan tertentu
python -m keuanganku daftar --semua --jenis keluar

# Laporan bulanan
python -m keuanganku laporan
python -m keuanganku laporan -b 2026-11

# Saldo, hapus, dan ekspor
python -m keuanganku saldo
python -m keuanganku hapus 1
python -m keuanganku ekspor -b 2026-11 -o november.csv
```

Contoh keluaran laporan:

```
=== LAPORAN 2026-11 ===
Jumlah transaksi : 4
Pemasukan        : Rp5.000.000
Pengeluaran      : Rp400.000
Selisih          : Rp4.600.000 (surplus)

Pengeluaran per kategori:
  makan            Rp300.000   75%  ███████████████
  transport        Rp100.000   25%  █████
```

## 🗂️ Struktur Project

```
keuanganku/
├── keuanganku/
│   ├── __init__.py
│   ├── __main__.py       # titik masuk: python -m keuanganku
│   ├── cli.py            # perintah & tampilan terminal
│   ├── transactions.py   # tambah, hapus, filter transaksi
│   ├── report.py         # saldo & laporan bulanan
│   ├── storage.py        # simpan/muat JSON
│   └── utils.py          # format rupiah & validasi
├── tests/
│   └── test_keuanganku.py
├── data/                 # db.json dibuat otomatis di sini
├── pyproject.toml
├── LICENSE
└── README.md
```

## 🧪 Menjalankan Tes

```bash
python -m unittest discover -s tests -v
```

## ⚙️ Konfigurasi

Lokasi file data bisa diubah lewat environment variable:

```bash
KEUANGANKU_DATA=/path/ke/data.json python -m keuanganku saldo
```

## 🛣️ Rencana Pengembangan

- [ ] Anggaran (budget) per kategori
- [ ] Transaksi berulang (langganan bulanan)
- [ ] Laporan tahunan
- [ ] Antarmuka web

## 📄 Lisensi

MIT. Silakan dipakai dan dikembangkan.
