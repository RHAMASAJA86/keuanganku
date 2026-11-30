import csv
import os
import tempfile
import unittest
from pathlib import Path

from keuanganku import cli, report, storage, transactions
from keuanganku.utils import KeuanganError, format_rupiah, parse_bulan, parse_jumlah


def db_contoh():
    db = storage.db_kosong()
    transactions.tambah(db, "masuk", 5000000, "gaji", "", "2026-11-01")
    transactions.tambah(db, "keluar", 300000, "makan", "", "2026-11-05")
    transactions.tambah(db, "keluar", 100000, "transport", "", "2026-11-06")
    transactions.tambah(db, "keluar", 50000, "makan", "", "2026-10-30")
    return db


class TestUtils(unittest.TestCase):
    def test_format_rupiah(self):
        self.assertEqual(format_rupiah(1500000), "Rp1.500.000")
        self.assertEqual(format_rupiah(-2000), "-Rp2.000")

    def test_parse_jumlah(self):
        self.assertEqual(parse_jumlah("25.000"), 25000)
        for salah in ("abc", "0", "-5", "1.5"):
            with self.assertRaises(KeuanganError):
                parse_jumlah(salah)

    def test_parse_bulan(self):
        self.assertEqual(parse_bulan("2026-11"), "2026-11")
        with self.assertRaises(KeuanganError):
            parse_bulan("2026-13")


class TestTransaksi(unittest.TestCase):
    def test_tambah_dan_id_bertambah(self):
        db = db_contoh()
        self.assertEqual([t["id"] for t in db["transaksi"]], [1, 2, 3, 4])

    def test_kategori_dinormalisasi(self):
        db = storage.db_kosong()
        t = transactions.tambah(db, "keluar", 1000, "  MaKan ")
        self.assertEqual(t["kategori"], "makan")

    def test_tanggal_salah_ditolak(self):
        with self.assertRaises(KeuanganError):
            transactions.tambah(storage.db_kosong(), "masuk", 1000, tanggal="31-12-2026")

    def test_hapus(self):
        db = db_contoh()
        transactions.hapus(db, 2)
        self.assertEqual(len(db["transaksi"]), 3)
        with self.assertRaises(KeuanganError):
            transactions.hapus(db, 99)


class TestLaporan(unittest.TestCase):
    def test_laporan_bulanan(self):
        r = report.laporan_bulanan(db_contoh(), "2026-11")
        self.assertEqual(r["pemasukan"], 5000000)
        self.assertEqual(r["pengeluaran"], 400000)
        self.assertEqual(r["selisih"], 4600000)
        self.assertEqual(r["kategori_keluar"][0]["kategori"], "makan")
        self.assertEqual(r["kategori_keluar"][0]["persen"], 75)

    def test_bulan_lain_tidak_tercampur(self):
        r = report.laporan_bulanan(db_contoh(), "2026-10")
        self.assertEqual(r["pengeluaran"], 50000)
        self.assertEqual(r["pemasukan"], 0)

    def test_saldo_total(self):
        self.assertEqual(report.saldo_total(db_contoh()), 4550000)


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["KEUANGANKU_DATA"] = str(Path(self.tmp.name) / "db.json")

    def tearDown(self):
        os.environ.pop("KEUANGANKU_DATA", None)
        self.tmp.cleanup()

    def test_alur_lengkap_dan_persisten(self):
        self.assertEqual(cli.main(["masuk", "1000000", "-k", "gaji", "-t", "2026-11-01"]), 0)
        self.assertEqual(cli.main(["keluar", "20000", "-k", "makan", "-t", "2026-11-02"]), 0)
        db = storage.muat()
        self.assertEqual(len(db["transaksi"]), 2)
        self.assertEqual(report.saldo_total(db), 980000)

    def test_input_salah_mengembalikan_kode_1(self):
        self.assertEqual(cli.main(["keluar", "abc"]), 1)

    def test_ekspor_csv(self):
        cli.main(["masuk", "5000", "-t", "2026-11-01"])
        out = Path(self.tmp.name) / "out.csv"
        self.assertEqual(cli.main(["ekspor", "-o", str(out)]), 0)
        with open(out, newline="", encoding="utf-8") as f:
            baris = list(csv.reader(f))
        self.assertEqual(len(baris), 2)
        self.assertEqual(baris[0][0], "id")


if __name__ == "__main__":
    unittest.main()
