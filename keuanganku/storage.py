"""Penyimpanan data ke file JSON."""

import json
import os
from pathlib import Path

from .utils import KeuanganError


def data_file() -> Path:
    env = os.environ.get("KEUANGANKU_DATA")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent / "data" / "db.json"


def db_kosong() -> dict:
    return {"transaksi": []}


def muat() -> dict:
    path = data_file()
    try:
        with open(path, "r", encoding="utf-8") as f:
            db = json.load(f)
    except FileNotFoundError:
        return db_kosong()
    except (json.JSONDecodeError, OSError) as err:
        raise KeuanganError(f"Gagal membaca data ({path}): {err}")
    db.setdefault("transaksi", [])
    return db


def simpan(db: dict) -> None:
    path = data_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)  # tulis atomik supaya data tidak rusak
