"""Data, pengaturan, dan fungsi yang dipakai bersama oleh semua halaman."""
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import streamlit as st

from topsis import hitung_topsis

FILE_DATA = Path(__file__).parent / "hotel_dataset.xlsx"

# Label dan satuan berbahasa Indonesia untuk kriteria bawaan.
LABEL = {
    "C1": ("Harga per malam", "Rp"),
    "C2": ("Rating tamu", "skor 1-10"),
    "C3": ("Jarak ke stasiun", "km"),
    "C4": ("Jumlah fasilitas", "item"),
    "C5": ("Luas kamar", "m²"),
}

BOBOT_BARU = 10.0  # bobot awal (%) untuk kriteria yang baru ditambahkan


@st.cache_data
def baca_excel(path: str, waktu_ubah: float):
    """Baca Excel. waktu_ubah membuat cache diperbarui saat file diganti."""
    hotel = pd.read_excel(path, sheet_name="data_hotel")
    kriteria = pd.read_excel(path, sheet_name="criteria")
    hotel.columns = hotel.columns.str.strip()
    kriteria.columns = kriteria.columns.str.strip()

    # Kolom "C1_Price_Rp" menjadi "C1" supaya cocok dengan sheet criteria.
    hotel.columns = ["Hotel"] + [k.split("_")[0] for k in hotel.columns[1:]]
    kriteria = kriteria.set_index("Code")
    hilang = [k for k in kriteria.index if k not in hotel.columns]
    if hilang:
        raise ValueError(f"Kolom untuk kriteria {', '.join(hilang)} tidak ada di sheet data_hotel.")
    return hotel[["Hotel", *kriteria.index]], kriteria


def data_awal():
    """Data hotel dan kriteria sesuai isi Excel, sebelum diedit pengguna."""
    try:
        hotel, kriteria = baca_excel(str(FILE_DATA), FILE_DATA.stat().st_mtime)
    except Exception as e:
        st.error(f"Gagal membaca `{FILE_DATA.name}`: {e}")
        st.stop()
    kode = list(kriteria.index)
    tabel = pd.DataFrame(
        {
            "Kode": kode,
            "Kriteria": [LABEL[k][0] if k in LABEL else str(kriteria.at[k, "Name_Criteria"]) for k in kode],
            "Satuan": [LABEL[k][1] if k in LABEL else str(kriteria.at[k, "Unit"]) for k in kode],
            "Jenis": [str(kriteria.at[k, "Attribute"]).strip().capitalize() for k in kode],
            "Bobot": [round(float(kriteria.at[k, "Weight"]) * 100, 2) for k in kode],
        }
    )
    return hotel.copy(), tabel


def siapkan_sesi():
    """Isi nilai awal, dan jaga agar pengaturan tidak hilang saat pindah halaman."""
    sesi = st.session_state
    if "data_hotel" not in sesi or "kriteria" not in sesi:
        sesi["data_hotel"], sesi["kriteria"] = data_awal()

    # Streamlit menghapus nilai widget yang tidak tampil di halaman aktif.
    # Menulis ulang nilainya di setiap pemuatan mencegah hal itu.
    sesi["anggaran"] = sesi.get("anggaran")


def ambil_kriteria():
    """Keterangan tiap kriteria menurut isi tabel saat ini, termasuk hasil editan."""
    tabel = st.session_state["kriteria"].set_index("Kode")
    kode = list(tabel.index)
    teks = tabel[["Kriteria", "Satuan"]].fillna("").astype(str).apply(lambda kolom: kolom.str.strip())
    return SimpleNamespace(
        kode=kode,
        nama={k: teks.at[k, "Kriteria"] or k for k in kode},
        satuan=teks["Satuan"].to_dict(),
        jenis=tabel["Jenis"],
        bobot=tabel["Bobot"].fillna(0).astype(float),
    )


def bobot_ternormalisasi(info):
    """Bobot dengan total 1, atau None bila semua bobot 0."""
    total = info.bobot.sum()
    return info.bobot / total if total > 0 else None


def kriteria_aktif(info, tautan=True):
    """Sisihkan kriteria tambahan yang nilainya belum diisi untuk semua hotel, dan beri tahu pengguna."""
    data = st.session_state["data_hotel"].dropna(subset=["Hotel"])
    bawaan = set(data_awal()[1]["Kode"])
    belum = [k for k in info.kode if k not in bawaan and data[k].isna().any()]
    if not belum:
        return info

    for k in belum:
        hotel = ", ".join(data.loc[data[k].isna(), "Hotel"])
        st.warning(
            f"Kriteria {k} {info.nama[k]} belum dihitung karena nilainya belum lengkap. "
            f"Isi di menu Alternatif untuk: {hotel}."
        )
    if tautan:
        st.page_link("halaman/alternatif.py", label="Buka Alternatif", icon=":material/hotel:")
    kode = [k for k in info.kode if k not in belum]
    return SimpleNamespace(
        kode=kode, nama=info.nama, satuan=info.satuan, jenis=info.jenis.loc[kode], bobot=info.bobot.loc[kode]
    )


def tabel_edit(kunci, df, **pengaturan):
    """Tabel yang bisa diedit. Selalu dimulai dari data terakhir setiap kali halamannya dibuka."""
    sesi = st.session_state
    kunci = f"{kunci}_{sesi.get(f'versi_{kunci}', 0)}"
    if kunci not in sesi:
        sesi["tabel_dasar"] = df.reset_index(drop=True)
    return st.data_editor(sesi["tabel_dasar"], key=kunci, hide_index=True, width="stretch", **pengaturan)


def segarkan_tabel(kunci):
    """Buat ulang tabel edit agar menampilkan data terbaru."""
    st.session_state[f"versi_{kunci}"] = st.session_state.get(f"versi_{kunci}", 0) + 1


def beri_kode(tabel):
    """Beri kode dan bobot awal untuk kriteria yang baru ditambahkan, serta siapkan kolomnya di data hotel."""
    data = st.session_state["data_hotel"].copy()
    # Kolom kriteria yang sudah dihapus masih ada di data, jadi kodenya tidak dipakai ulang.
    terpakai = [*tabel["Kode"].dropna(), *data.columns]
    nomor = max((int(k[1:]) for k in terpakai if k[:1] == "C" and k[1:].isdigit()), default=0)
    tabel = tabel.reset_index(drop=True)
    for i in tabel.index[tabel["Kode"].isna()]:
        nomor += 1
        tabel.loc[i, ["Kode", "Bobot"]] = [f"C{nomor}", BOBOT_BARU]
        data[f"C{nomor}"] = float("nan")
    st.session_state["data_hotel"] = data
    return tabel


def edit_kriteria(kunci, kolom, keterangan, **pengaturan):
    """Tabel edit kriteria, dipakai di halaman Kriteria dan Pembobotan."""
    sesi = st.session_state

    def kembalikan():
        sesi["kriteria"] = data_awal()[1]
        segarkan_tabel(kunci)

    tabel = tabel_edit(
        kunci,
        sesi["kriteria"],
        column_order=["Kode", *kolom],
        column_config={
            "Kode": st.column_config.TextColumn("Kode", disabled=True),
            "Kriteria": st.column_config.TextColumn("Kriteria", required=True),
            "Satuan": st.column_config.TextColumn("Satuan"),
            "Jenis": st.column_config.SelectboxColumn("Jenis", options=["Cost", "Benefit"], required=True),
            "Bobot": st.column_config.NumberColumn(
                "Bobot (%)", min_value=0.0, max_value=100.0, step=0.01, format="localized", required=True
            ),
        },
        **pengaturan,
    )
    if tabel["Kode"].isna().any():
        sesi["kriteria"] = beri_kode(tabel)
        segarkan_tabel(kunci)
        st.rerun()
    sesi["kriteria"] = tabel
    st.caption(keterangan)
    st.button("Kembalikan data awal", on_click=kembalikan)


def hitung():
    """Hitung TOPSIS dari data dan bobot saat ini. Berhenti dengan pesan bila data belum layak."""
    info = kriteria_aktif(ambil_kriteria())
    if not info.kode:
        st.warning("Belum ada kriteria yang bisa dihitung.")
        st.page_link("halaman/kriteria.py", label="Buka Kriteria", icon=":material/checklist:")
        st.stop()

    bobot = bobot_ternormalisasi(info)
    if bobot is None:
        st.warning("Semua bobot bernilai 0. Naikkan minimal satu bobot.")
        st.page_link("halaman/pembobotan.py", label="Buka Pembobotan", icon=":material/tune:")
        st.stop()

    data = st.session_state["data_hotel"].copy()
    data["Hotel"] = data["Hotel"].astype("string").str.strip().replace("", pd.NA)
    lengkap = data.dropna(subset=["Hotel", *info.kode])
    if len(lengkap) < len(data):
        kurang = data.loc[~data.index.isin(lengkap.index), "Hotel"].fillna("tanpa nama")
        st.warning(f"Data belum lengkap, jadi tidak ikut dihitung: {', '.join(kurang)}.")

    ganda = lengkap.loc[lengkap["Hotel"].duplicated(), "Hotel"].unique()
    if len(ganda):
        st.error(f"Nama hotel tidak boleh sama: {', '.join(ganda)}.")
        st.page_link("halaman/alternatif.py", label="Buka Alternatif", icon=":material/hotel:")
        st.stop()

    anggaran = st.session_state["anggaran"]
    if anggaran is not None and "C1" in info.kode:
        lengkap = lengkap[lengkap["C1"] <= anggaran]
    if len(lengkap) < 2:
        st.warning(
            f"Hanya {len(lengkap)} hotel yang memenuhi syarat. TOPSIS membutuhkan minimal 2 hotel "
            "untuk dibandingkan. Naikkan harga maksimal atau tambah data hotel."
        )
        st.page_link("halaman/alternatif.py", label="Buka Alternatif", icon=":material/hotel:")
        st.stop()

    nilai = lengkap.set_index("Hotel")[info.kode].astype(float)
    return info, nilai, bobot, hitung_topsis(nilai, bobot, info.jenis)


def angka(x, desimal=0):
    """Format angka gaya Indonesia: 1.234,56"""
    return f"{x:,.{desimal}f}".translate(str.maketrans(",.", ".,"))


def nilai_bersatuan(satuan, x):
    if satuan == "Rp":
        return f"Rp {angka(x)}"
    teks = angka(x) if float(x).is_integer() else angka(x, 1)
    return teks if not satuan or satuan.lower().startswith("skor") else f"{teks} {satuan}"


def tabel_desimal(df, kolom=None):
    return df.style.format(precision=4, decimal=",", thousands=".", subset=kolom)
