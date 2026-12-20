import altair as alt
import streamlit as st

from umum import angka, hitung, nilai_bersatuan

st.title("Pemilihan Hotel di Kota Solo")
st.write(
    "Sistem pendukung keputusan dengan metode TOPSIS. "
    "Data hotel dari Trip.com untuk menginap 1-2 Februari 2027."
)

info, nilai, bobot, hasil = hitung()
peringkat = hasil.peringkat
terbaik, kedua = peringkat.iloc[0], peringkat.iloc[1]

anggaran = st.session_state["anggaran"]
keterangan_batas = f" dengan harga maksimal Rp {angka(anggaran)}" if anggaran is not None else ""

with st.container(border=True):
    st.caption("Rekomendasi terbaik")
    st.header(terbaik["Hotel"], anchor=False)
    st.write(
        f"Skor **{angka(terbaik['V'], 4)}** dari 1, unggul {angka(terbaik['V'] - kedua['V'], 4)} "
        f"atas {kedua['Hotel']}. Dibandingkan dari {len(peringkat)} hotel{keterangan_batas}."
    )
    for awal in range(0, len(info.kode), 5):
        for kolom, k in zip(st.columns(5), info.kode[awal : awal + 5]):
            naik = info.jenis[k].lower() == "cost"
            posisi = int(nilai[k].rank(method="min", ascending=naik)[terbaik["Hotel"]])
            with kolom:
                st.caption(info.nama[k])
                st.markdown(f"**{nilai_bersatuan(info.satuan[k], nilai.at[terbaik['Hotel'], k])}**")
                st.caption(f"Terbaik ke-{posisi}")

st.subheader("Skor preferensi tiap hotel")
# Warna netral ini terbaca di tema terang maupun gelap.
grafik = peringkat.assign(
    Skor=peringkat["V"].map(lambda v: angka(v, 4)),
    Warna=["#257de0"] + ["#a3abb7"] * (len(peringkat) - 1),
)
dasar = alt.Chart(grafik).encode(
    y=alt.Y("Hotel:N", sort=list(peringkat["Hotel"]), title=None,
            axis=alt.Axis(labelLimit=220, ticks=False, domain=False)),
    x=alt.X("V:Q", scale=alt.Scale(domain=[0, 1.1]), axis=None),
    tooltip=["Peringkat:Q", "Hotel:N", alt.Tooltip("Skor:N", title="Skor V")],
)
batang = dasar.mark_bar(size=22, cornerRadiusEnd=4).encode(color=alt.Color("Warna:N", scale=None))
label = dasar.mark_text(align="left", dx=6, fontSize=13, color="#757b85").encode(text="Skor:N")
st.altair_chart((batang + label).properties(height=44 * len(peringkat)), width="stretch")
st.caption("Makin mendekati 1, makin dekat hotel itu dengan kondisi ideal.")
