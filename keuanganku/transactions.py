"""Logika pencatatan transaksi."""

from .utils import (
    KeuanganError,
    normalisasi_kategori,
    parse_jumlah,
    parse_tanggal,
)

JENIS = ("masuk", "keluar")


def _id_berikutnya(db: dict) -> int:
    return max((t["id"] for t in db["transaksi"]), default=0) + 1


def tambah(db, jenis, jumlah, kategori="lainnya", catatan="", tanggal=None) -> dict:
    if jenis not in JENIS:
        raise KeuanganError(f"Jenis harus salah satu dari: {', '.join(JENIS)}")
    transaksi = {
        "id": _id_berikutnya(db),
        "tanggal": parse_tanggal(tanggal),
        "jenis": jenis,
        "kategori": normalisasi_kategori(kategori),
        "jumlah": parse_jumlah(jumlah),
        "catatan": (catatan or "").strip(),
    }
    db["transaksi"].append(transaksi)
    return transaksi


def hapus(db, id_transaksi: int) -> dict:
    for t in db["transaksi"]:
        if t["id"] == id_transaksi:
            db["transaksi"].remove(t)
            return t
    raise KeuanganError(f"Transaksi dengan ID {id_transaksi} tidak ditemukan.")


def filter_transaksi(db, bulan=None, jenis=None) -> list:
    hasil = [
        t
        for t in db["transaksi"]
        if (bulan is None or t["tanggal"].startswith(bulan))
        and (jenis is None or t["jenis"] == jenis)
    ]
    return sorted(hasil, key=lambda t: (t["tanggal"], t["id"]))
