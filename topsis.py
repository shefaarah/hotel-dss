"""Perhitungan TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)."""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class HasilTopsis:
    pembagi: pd.Series       # akar jumlah kuadrat tiap kriteria
    normalisasi: pd.DataFrame  # matriks R
    terbobot: pd.DataFrame     # matriks Y
    ideal: pd.DataFrame        # baris A+ dan A-
    peringkat: pd.DataFrame    # kolom Peringkat, Hotel, D+, D-, V


def hitung_topsis(nilai: pd.DataFrame, bobot: pd.Series, jenis: pd.Series) -> HasilTopsis:
    """Hitung peringkat TOPSIS.

    nilai : baris = alternatif (nama hotel sebagai index), kolom = kode kriteria
    bobot : bobot per kode kriteria; dinormalisasi agar totalnya 1
    jenis : "cost" atau "benefit" per kode kriteria

    Bobot dan jenis dicocokkan lewat kode kriteria, bukan lewat urutan kolom.
    """
    kode = list(nilai.columns)
    X = nilai.astype(float)
    w = bobot.loc[kode].astype(float)
    if w.sum() <= 0:
        raise ValueError("Total bobot harus lebih dari 0.")
    w = w / w.sum()

    jenis = jenis.loc[kode].str.strip().str.lower()
    tidak_dikenal = sorted(set(jenis) - {"cost", "benefit"})
    if tidak_dikenal:
        raise ValueError(f"Jenis kriteria tidak dikenal: {', '.join(tidak_dikenal)}")
    cost = jenis == "cost"

    # 1-2. Normalisasi vektor (kolom yang semuanya 0 tetap 0)
    pembagi = np.sqrt((X**2).sum())
    R = X / pembagi.replace(0, 1)

    # 3. Normalisasi terbobot
    Y = R * w

    # 4. Solusi ideal: untuk kriteria cost, nilai terkecil adalah yang terbaik
    ideal_positif = Y.min().where(cost, Y.max())
    ideal_negatif = Y.max().where(cost, Y.min())

    # 5. Jarak Euclidean ke kedua solusi ideal
    d_plus = np.sqrt(((Y - ideal_positif) ** 2).sum(axis=1))
    d_min = np.sqrt(((Y - ideal_negatif) ** 2).sum(axis=1))

    # 6. Nilai preferensi (0 bila semua alternatif identik)
    total = d_plus + d_min
    v = (d_min / total.where(total > 0)).fillna(0.0)

    peringkat = pd.DataFrame(
        {"Hotel": X.index, "D+": d_plus.values, "D-": d_min.values, "V": v.values}
    ).sort_values("V", ascending=False, kind="stable", ignore_index=True)
    peringkat.insert(0, "Peringkat", peringkat["V"].rank(method="min", ascending=False).astype(int))

    return HasilTopsis(
        pembagi=pembagi,
        normalisasi=R,
        terbobot=Y,
        ideal=pd.DataFrame([ideal_positif, ideal_negatif], index=["A+ (ideal positif)", "A- (ideal negatif)"]),
        peringkat=peringkat,
    )
