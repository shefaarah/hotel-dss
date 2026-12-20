import streamlit as st

from umum import ambil_kriteria, edit_kriteria, kriteria_aktif

st.title("Kriteria")
st.write("Aspek yang dipakai untuk menilai setiap hotel.")

edit_kriteria(
    "editor_kriteria",
    ["Kriteria", "Satuan", "Jenis"],
    "Klik dua kali pada sel untuk mengubahnya. Untuk menambah kriteria, isi baris paling bawah; kodenya dibuat "
    "otomatis setelah nama dan jenis terisi. Untuk menghapus, centang kotak di kiri baris lalu klik ikon tempat sampah.",
    num_rows="dynamic",
)
kriteria_aktif(ambil_kriteria())

st.subheader("Jenis kriteria")
st.markdown(
    "- **Cost**: nilai yang lebih kecil lebih disukai, misalnya harga.\n"
    "- **Benefit**: nilai yang lebih besar lebih disukai, misalnya rating."
)
