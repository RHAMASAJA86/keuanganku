"""Fungsi bantu: format rupiah dan validasi input."""

import re
from datetime import date, datetime


class KeuanganError(Exception):
    """Error yang pesannya aman ditampilkan langsung ke pengguna."""


def format_rupiah(angka: int) -> str:
    teks = f"{abs(angka):,}".replace(",", ".")
    return f"-Rp{teks}" if angka < 0 else f"Rp{teks}"


def parse_jumlah(nilai) -> int:
    teks = str(nilai).strip()
    # angka polos (25000) atau dengan titik ribuan (25.000)
    if not re.fullmatch(r"\d+|\d{1,3}(\.\d{3})+", teks):
        raise KeuanganError("Jumlah harus berupa angka bulat, contoh: 25000 atau 25.000")
    angka = int(teks.replace(".", ""))
    if angka <= 0:
        raise KeuanganError("Jumlah harus lebih dari 0.")
    return angka


def parse_tanggal(nilai=None) -> str:
    """Kembalikan tanggal format YYYY-MM-DD. Kosong = hari ini."""
    if not nilai:
        return date.today().isoformat()
    try:
        return datetime.strptime(nilai, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise KeuanganError("Format tanggal harus YYYY-MM-DD, contoh: 2026-11-30")


def parse_bulan(nilai=None) -> str:
    """Kembalikan bulan format YYYY-MM. Kosong = bulan ini."""
    if not nilai:
        return date.today().strftime("%Y-%m")
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", nilai):
        raise KeuanganError("Format bulan harus YYYY-MM, contoh: 2026-11")
    return nilai


def normalisasi_kategori(nilai) -> str:
    kategori = (nilai or "").strip().lower()
    return kategori or "lainnya"
