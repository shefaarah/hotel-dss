import pandas as pd
import streamlit as st

from umum import ambil_kriteria, angka, bobot_ternormalisasi, edit_kriteria, kriteria_aktif

st.title("Pembobotan")
st.write("Ketik bobot tiap kriteria sesuai tingkat kepentingannya.")

edit_kriteria(
    "editor_bobot",
    ["Kriteria", "Jenis", "Bobot"],
    "Klik dua kali pada sel untuk mengubahnya, lalu tekan Enter.",
)

info = kriteria_aktif(ambil_kriteria())
bobot = bobot_ternormalisasi(info)
total = info.bobot.sum()

st.subheader("Bobot yang dipakai")
if bobot is None:
    st.warning("Semua bobot bernilai 0. Isi minimal satu bobot.")
    st.stop()
if abs(total - 100) < 0.005:
    st.success("Total bobot 100%.")
else:
    st.info(f"Total bobot {angka(total, 2)}%, jadi disesuaikan secara otomatis menjadi 100%.")

st.dataframe(
    pd.DataFrame(
        {
            "Kode": info.kode,
            "Kriteria": [info.nama[k] for k in info.kode],
            "Bobot akhir": [angka(bobot[k], 4) for k in info.kode],
            "Persen": [f"{angka(bobot[k] * 100, 2)}%" for k in info.kode],
        }
    ),
    hide_index=True,
    width="stretch",
)
st.latex(r"w_j = \frac{b_j}{\sum_{j=1}^{n} b_j}")
st.caption("b adalah bobot yang Anda ketik dan w adalah bobot akhir yang dipakai dalam perhitungan.")
