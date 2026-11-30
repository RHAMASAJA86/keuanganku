"""Perhitungan saldo dan laporan bulanan."""

from .transactions import filter_transaksi


def total(daftar, jenis) -> int:
    return sum(t["jumlah"] for t in daftar if t["jenis"] == jenis)


def saldo_total(db) -> int:
    semua = db["transaksi"]
    return total(semua, "masuk") - total(semua, "keluar")


def _per_kategori(daftar, jenis) -> list:
    jumlah_total = total(daftar, jenis)
    akumulasi = {}
    for t in daftar:
        if t["jenis"] == jenis:
            akumulasi[t["kategori"]] = akumulasi.get(t["kategori"], 0) + t["jumlah"]
    hasil = [
        {
            "kategori": kat,
            "total": nilai,
            "persen": round(nilai / jumlah_total * 100) if jumlah_total else 0,
        }
        for kat, nilai in akumulasi.items()
    ]
    return sorted(hasil, key=lambda x: x["total"], reverse=True)


def laporan_bulanan(db, bulan) -> dict:
    daftar = filter_transaksi(db, bulan=bulan)
    pemasukan = total(daftar, "masuk")
    pengeluaran = total(daftar, "keluar")
    return {
        "bulan": bulan,
        "jumlah_transaksi": len(daftar),
        "pemasukan": pemasukan,
        "pengeluaran": pengeluaran,
        "selisih": pemasukan - pengeluaran,
        "kategori_masuk": _per_kategori(daftar, "masuk"),
        "kategori_keluar": _per_kategori(daftar, "keluar"),
    }
