import streamlit as st

from umum import siapkan_sesi

st.set_page_config(page_title="SPK Hotel Solo - TOPSIS", page_icon="🏨", layout="wide")

siapkan_sesi()

st.navigation(
    [
        st.Page("halaman/beranda.py", title="Beranda", icon=":material/home:", default=True),
        st.Page("halaman/alternatif.py", title="Alternatif", icon=":material/hotel:"),
        st.Page("halaman/kriteria.py", title="Kriteria", icon=":material/checklist:"),
        st.Page("halaman/pembobotan.py", title="Pembobotan", icon=":material/tune:"),
        st.Page("halaman/perhitungan.py", title="Perhitungan", icon=":material/calculate:"),
    ]
).run()
