"""Memuat tabel GOLD Parquet ke PostgreSQL sebagai serving layer dashboard."""
import json
import os
import sys

import numpy as np
import pandas as pd
import psycopg2
from pandas.api import types as pandas_types
from psycopg2 import sql
from psycopg2.extras import Json, execute_values

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402

TABEL_GOLD = (
    "gold_cube",
    "gold_rollup_wilayah",
    "gold_harian",
    "gold_heatmap_kirim_rating",
    "gold_kuantil_kirim",
    "gold_kuantil_nilai",
    "gold_jam_hari",
    "gold_metode_bayar",
    "gold_data_quality",
)


def _tipe_postgres(dtype):
    if pandas_types.is_bool_dtype(dtype):
        return "BOOLEAN"
    if pandas_types.is_integer_dtype(dtype):
        return "BIGINT"
    if pandas_types.is_float_dtype(dtype):
        return "DOUBLE PRECISION"
    if pandas_types.is_datetime64_any_dtype(dtype):
        return "TIMESTAMP"
    return "TEXT"


def _nilai_postgres(nilai):
    if pd.isna(nilai):
        return None
    if isinstance(nilai, pd.Timestamp):
        return nilai.to_pydatetime()
    if isinstance(nilai, np.generic):
        return nilai.item()
    return nilai


def _muat_tabel(kursor, nama, dataframe):
    kolom = list(dataframe.columns)
    if not kolom:
        raise ValueError(f"Tabel GOLD {nama} tidak memiliki kolom.")

    definisi = sql.SQL(", ").join(
        sql.SQL("{} {}").format(sql.Identifier(k), sql.SQL(_tipe_postgres(dataframe[k].dtype)))
        for k in kolom
    )
    kursor.execute(sql.SQL("DROP TABLE IF EXISTS {}").format(sql.Identifier(nama)))
    kursor.execute(
        sql.SQL("CREATE TABLE {} ({})").format(sql.Identifier(nama), definisi)
    )

    if not dataframe.empty:
        kolom_sql = sql.SQL(", ").join(map(sql.Identifier, kolom))
        perintah = sql.SQL("INSERT INTO {} ({}) VALUES %s").format(
            sql.Identifier(nama), kolom_sql
        )
        baris = (
            tuple(_nilai_postgres(nilai) for nilai in row)
            for row in dataframe.itertuples(index=False, name=None)
        )
        execute_values(kursor, perintah.as_string(kursor.connection), baris, page_size=1000)


def muat_gold_ke_postgres():
    """Ganti seluruh tabel GOLD dalam satu transaksi agar dashboard tidak melihat data parsial."""
    meta_path = os.path.join(config.GOLD_DIR, "gold_metadata.json")
    if not os.path.exists(meta_path):
        raise FileNotFoundError(
            f"Metadata GOLD tidak ditemukan: {meta_path}. Jalankan pipeline Spark terlebih dahulu."
        )
    with open(meta_path, encoding="utf-8") as file:
        metadata = json.load(file)

    tabel = {
        nama: pd.read_parquet(os.path.join(config.GOLD_DIR, f"{nama}.parquet"))
        for nama in TABEL_GOLD
    }

    conn = psycopg2.connect(
        host=config.POSTGRES_HOST,
        port=config.POSTGRES_PORT,
        dbname=config.POSTGRES_DB,
        user=config.POSTGRES_USER,
        password=config.POSTGRES_PASSWORD,
        connect_timeout=10,
    )
    try:
        with conn:
            with conn.cursor() as kursor:
                for nama, dataframe in tabel.items():
                    _muat_tabel(kursor, nama, dataframe)
                    print(f"[postgres] {nama:<28} {len(dataframe):>7,} baris")

                kursor.execute("""
                    CREATE TABLE IF NOT EXISTS gold_metadata (
                        id SMALLINT PRIMARY KEY CHECK (id = 1),
                        metadata JSONB NOT NULL,
                        loaded_at TIMESTAMPTZ NOT NULL
                    )
                """)
                kursor.execute(
                    """
                    INSERT INTO gold_metadata (id, metadata, loaded_at)
                    VALUES (1, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (id) DO UPDATE
                    SET metadata = EXCLUDED.metadata,
                        loaded_at = EXCLUDED.loaded_at
                    """,
                    (Json(metadata),),
                )
    finally:
        conn.close()


if __name__ == "__main__":
    muat_gold_ke_postgres()
