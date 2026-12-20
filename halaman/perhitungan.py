from io import BytesIO

import pandas as pd
import streamlit as st

from umum import hitung, nilai_bersatuan, tabel_desimal


def buat_excel(sheets):
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nama_sheet, (df, pakai_index) in sheets.items():
            df.to_excel(writer, sheet_name=nama_sheet, index=pakai_index)
    return buffer.getvalue()


st.title("Perhitungan")
st.write(
    "Langkah metode TOPSIS dari data awal sampai peringkat akhir. "
    "Semua tabel di sini dihitung otomatis dari isi menu Alternatif, Kriteria, dan Pembobotan."
)

info, nilai, bobot, hasil = hitung()
judul = {k: f"{k} {info.nama[k]}" for k in info.kode}

st.subheader("1. Matriks keputusan dan bobot")
st.dataframe(
    nilai.rename(columns=judul).style.format(
        {judul[k]: (lambda x, k=k: nilai_bersatuan(info.satuan[k], x)) for k in info.kode}
    ),
    width="stretch",
)
st.dataframe(tabel_desimal(bobot.rename(index=judul).rename("Bobot").to_frame().T), width="stretch")

st.subheader("2. Matriks normalisasi (R)")
st.latex(r"r_{ij} = \frac{x_{ij}}{\sqrt{\sum_{i=1}^{m} x_{ij}^2}}")
st.caption("Pembagi tiap kriteria:")
st.dataframe(tabel_desimal(hasil.pembagi.rename(index=judul).rename("Pembagi").to_frame().T), width="stretch")
st.dataframe(tabel_desimal(hasil.normalisasi.rename(columns=judul)), width="stretch")

st.subheader("3. Matriks normalisasi terbobot (Y)")
st.latex(r"y_{ij} = w_j \cdot r_{ij}")
st.dataframe(tabel_desimal(hasil.terbobot.rename(columns=judul)), width="stretch")

st.subheader("4. Solusi ideal positif dan negatif")
st.write(
    "Untuk kriteria benefit, A+ adalah nilai terbesar dan A- nilai terkecil. "
    "Untuk kriteria cost berlaku sebaliknya."
)
st.dataframe(tabel_desimal(hasil.ideal.rename(columns=judul)), width="stretch")

st.subheader("5. Jarak ke solusi ideal, nilai preferensi, dan peringkat")
st.latex(
    r"D_i^{\pm} = \sqrt{\sum_{j=1}^{n} \left(y_{ij} - A_j^{\pm}\right)^2}"
    r"\qquad V_i = \frac{D_i^-}{D_i^+ + D_i^-}"
)
st.dataframe(tabel_desimal(hasil.peringkat, ["D+", "D-", "V"]), hide_index=True, width="stretch")

st.download_button(
    "Unduh hasil (Excel)",
    data=buat_excel(
        {
            "Peringkat": (hasil.peringkat, False),
            "Data": (nilai.rename(columns=judul), True),
            "Bobot": (bobot.rename(index=judul).rename("Bobot").to_frame(), True),
            "Normalisasi R": (hasil.normalisasi.rename(columns=judul), True),
            "Terbobot Y": (hasil.terbobot.rename(columns=judul), True),
            "Solusi ideal": (hasil.ideal.rename(columns=judul), True),
        }
    ),
    file_name="hasil_topsis_hotel_solo.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
