import streamlit as st

from umum import LABEL, ambil_kriteria, angka, data_awal, kriteria_aktif, segarkan_tabel, tabel_edit

# Judul pendek supaya semua kolom muat di tabel, dipakai selama nama kriterianya belum diubah.
JUDUL = {"C1": "Harga (Rp)", "C2": "Rating", "C3": "Jarak (km)", "C4": "Fasilitas", "C5": "Kamar (m²)"}

sesi = st.session_state
info = ambil_kriteria()


def judul_kolom(k):
    if LABEL.get(k) == (info.nama[k], info.satuan[k]):
        return JUDUL[k]
    return f"{info.nama[k]} ({info.satuan[k]})" if info.satuan[k] else info.nama[k]


def kembalikan_data():
    awal = data_awal()[0]
    # Nilai untuk kriteria tambahan tidak ada di Excel, jadi ambil dari data saat ini.
    kini = sesi["data_hotel"].dropna(subset=["Hotel"]).drop_duplicates("Hotel").set_index("Hotel")
    for k in kini.columns.difference(awal.columns):
        awal[k] = awal["Hotel"].map(kini[k])
    sesi["data_hotel"] = awal
    segarkan_tabel("editor_hotel")


st.title("Alternatif")
st.write("Daftar hotel yang dibandingkan.")

sesi["data_hotel"] = tabel_edit(
    "editor_hotel",
    sesi["data_hotel"],
    num_rows="dynamic",
    column_order=["Hotel", *info.kode],
    column_config={
        "Hotel": st.column_config.TextColumn("Hotel", required=True, width=200),
        **{
            k: st.column_config.NumberColumn(
                judul_kolom(k),
                width=112,
                min_value=0.0,
                max_value=10.0 if info.satuan[k] == "skor 1-10" else None,
                format="localized",
                required=True,
            )
            for k in info.kode
        },
    },
)
st.caption(
    "Klik dua kali pada sel untuk mengubah nilai. Untuk menambah hotel, isi semua kolom di baris paling bawah. "
    "Untuk menghapus, centang kotak di kiri baris lalu klik ikon tempat sampah."
)
st.button("Kembalikan data awal", on_click=kembalikan_data)

aktif = kriteria_aktif(info, tautan=False)

if "C1" in info.kode:
    st.subheader("Batas harga")
    st.write("Isi harga tertinggi yang Anda mau, lalu tekan Enter. Hotel yang lebih mahal tidak ikut dihitung.")
    st.number_input(
        "Harga maksimal per malam (Rp)",
        min_value=0,
        value=None,  # kolom yang dikosongkan berarti tanpa batas
        step=50_000,
        key="anggaran",
        placeholder="Tanpa batas",
        width=320,
    )

    batas = sesi["anggaran"]
    if batas is not None:
        data = sesi["data_hotel"].dropna(subset=["Hotel", *aktif.kode])
        masuk = data["C1"] <= batas
        st.markdown(f"**{masuk.sum()} dari {len(data)} hotel ikut dihitung** dengan batas Rp {angka(batas)}.")
        st.dataframe(
            data.assign(
                Harga=data["C1"].map(lambda x: f"Rp {angka(x)}"),
                Status=masuk.map({True: "✅ Ikut dihitung", False: "❌ Di atas batas"}),
            ).sort_values("C1")[["Hotel", "Harga", "Status"]],
            hide_index=True,
            width="stretch",
        )
        if masuk.sum() < 2:
            st.warning("Minimal 2 hotel diperlukan untuk perhitungan. Naikkan batas harga.")
        else:
            st.page_link("halaman/beranda.py", label="Lihat rekomendasi", icon=":material/arrow_forward:")
