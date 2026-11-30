"""Antarmuka command line KeuanganKu."""

import argparse
import csv
import sys

from . import __version__, report, storage, transactions
from .utils import KeuanganError, format_rupiah, parse_bulan


def buat_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="keuanganku",
        description="KeuanganKu: catat pemasukan & pengeluaran, lihat laporan bulanan.",
    )
    parser.add_argument("--versi", action="version", version=f"KeuanganKu {__version__}")
    sub = parser.add_subparsers(dest="perintah", required=True)

    for nama, bantuan in (("masuk", "Catat pemasukan"), ("keluar", "Catat pengeluaran")):
        p = sub.add_parser(nama, help=bantuan)
        p.add_argument("jumlah", help="Nominal rupiah, contoh: 25000")
        p.add_argument("-k", "--kategori", default="lainnya", help="Contoh: makan, gaji, transport")
        p.add_argument("-c", "--catatan", default="", help="Catatan tambahan")
        p.add_argument("-t", "--tanggal", help="YYYY-MM-DD (default: hari ini)")

    p = sub.add_parser("daftar", help="Tampilkan daftar transaksi")
    p.add_argument("-b", "--bulan", help="YYYY-MM (default: bulan ini)")
    p.add_argument("--semua", action="store_true", help="Tampilkan semua bulan")
    p.add_argument("--jenis", choices=transactions.JENIS, help="Filter masuk/keluar")

    p = sub.add_parser("laporan", help="Laporan bulanan")
    p.add_argument("-b", "--bulan", help="YYYY-MM (default: bulan ini)")

    sub.add_parser("saldo", help="Saldo keseluruhan")

    p = sub.add_parser("hapus", help="Hapus transaksi berdasarkan ID")
    p.add_argument("id", type=int)

    p = sub.add_parser("ekspor", help="Ekspor transaksi ke CSV")
    p.add_argument("-b", "--bulan", help="YYYY-MM (default: semua)")
    p.add_argument("-o", "--output", default="keuanganku.csv")
    return parser


def cmd_catat(db, args) -> None:
    t = transactions.tambah(
        db, args.perintah, args.jumlah, args.kategori, args.catatan, args.tanggal
    )
    storage.simpan(db)
    label = "Pemasukan" if t["jenis"] == "masuk" else "Pengeluaran"
    print(f"✔ {label} {format_rupiah(t['jumlah'])} ({t['kategori']}) dicatat. ID: {t['id']}")


def cmd_daftar(db, args) -> None:
    bulan = None if args.semua else parse_bulan(args.bulan)
    daftar = transactions.filter_transaksi(db, bulan=bulan, jenis=args.jenis)
    if not daftar:
        print("Belum ada transaksi.")
        return
    print(f"{'ID':<5}{'TANGGAL':<12}{'JENIS':<9}{'KATEGORI':<14}{'JUMLAH':>14}  CATATAN")
    for t in daftar:
        print(
            f"{t['id']:<5}{t['tanggal']:<12}{t['jenis']:<9}{t['kategori']:<14}"
            f"{format_rupiah(t['jumlah']):>14}  {t['catatan']}"
        )


def _cetak_kategori(judul, baris) -> None:
    if not baris:
        return
    print(f"\n{judul}")
    for b in baris:
        bar = "█" * max(1, b["persen"] // 5) if b["total"] else ""
        print(f"  {b['kategori']:<14}{format_rupiah(b['total']):>14}  {b['persen']:>3}%  {bar}")


def cmd_laporan(db, args) -> None:
    r = report.laporan_bulanan(db, parse_bulan(args.bulan))
    print(f"\n=== LAPORAN {r['bulan']} ===")
    print(f"Jumlah transaksi : {r['jumlah_transaksi']}")
    print(f"Pemasukan        : {format_rupiah(r['pemasukan'])}")
    print(f"Pengeluaran      : {format_rupiah(r['pengeluaran'])}")
    status = "surplus" if r["selisih"] >= 0 else "defisit"
    print(f"Selisih          : {format_rupiah(r['selisih'])} ({status})")
    _cetak_kategori("Pengeluaran per kategori:", r["kategori_keluar"])
    _cetak_kategori("Pemasukan per kategori:", r["kategori_masuk"])


def cmd_saldo(db, args) -> None:
    print(f"Saldo keseluruhan: {format_rupiah(report.saldo_total(db))}")


def cmd_hapus(db, args) -> None:
    t = transactions.hapus(db, args.id)
    storage.simpan(db)
    print(f"✔ Transaksi ID {t['id']} ({t['kategori']}, {format_rupiah(t['jumlah'])}) dihapus.")


def cmd_ekspor(db, args) -> None:
    bulan = parse_bulan(args.bulan) if args.bulan else None
    daftar = transactions.filter_transaksi(db, bulan=bulan)
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "tanggal", "jenis", "kategori", "jumlah", "catatan"])
        for t in daftar:
            w.writerow([t["id"], t["tanggal"], t["jenis"], t["kategori"], t["jumlah"], t["catatan"]])
    print(f"✔ {len(daftar)} transaksi diekspor ke {args.output}")


PERINTAH = {
    "masuk": cmd_catat,
    "keluar": cmd_catat,
    "daftar": cmd_daftar,
    "laporan": cmd_laporan,
    "saldo": cmd_saldo,
    "hapus": cmd_hapus,
    "ekspor": cmd_ekspor,
}


def main(argv=None) -> int:
    args = buat_parser().parse_args(argv)
    try:
        db = storage.muat()
        PERINTAH[args.perintah](db, args)
    except KeuanganError as err:
        print(f"✖ {err}", file=sys.stderr)
        return 1
    return 0
