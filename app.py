import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="SPK Pemilihan Hotel Solo (TOPSIS)",
    page_icon="🏨",
    layout="wide"
)

# --- LOAD DATA ---
@st.cache_data
def load_data(file_path="hotel_dataset.xlsx"):
    df_hotels = pd.read_excel(file_path, sheet_name="data_hotel")
    df_criteria = pd.read_excel(file_path, sheet_name="criteria")
    # Rapikan nama kolom jika masih ada spasi berlebih
    df_hotels.columns = df_hotels.columns.str.strip()
    df_criteria.columns = df_criteria.columns.str.strip()
    return df_hotels, df_criteria

# --- FUNGSI TOPSIS ---
def calculate_topsis(df_hotels, criteria_cols, types, weights):
    X = df_hotels[criteria_cols].values.astype(float)

    # 1. Pembagi normalisasi vektor
    divisors = np.sqrt((X ** 2).sum(axis=0))
    # 2. Matriks Normalisasi (R)
    R = X / divisors
    # 3. Matriks Normalisasi Terbobot (Y)
    Y = R * weights

    # 4. Solusi Ideal Positif (A+) dan Negatif (A-)
    A_plus = np.array([
        Y[:, j].min() if types[j].lower() == "cost" else Y[:, j].max()
        for j in range(len(criteria_cols))
    ])
    A_minus = np.array([
        Y[:, j].max() if types[j].lower() == "cost" else Y[:, j].min()
        for j in range(len(criteria_cols))
    ])

    # 5. Jarak ke Solusi Ideal (D+ dan D-)
    D_plus = np.sqrt(((Y - A_plus) ** 2).sum(axis=1))
    D_minus = np.sqrt(((Y - A_minus) ** 2).sum(axis=1))

    # 6. Nilai Preferensi (V)
    V = D_minus / (D_plus + D_minus)

    alt_col = df_hotels.columns[0]  # Kolom Alternatif / Alternative
    df_R = pd.DataFrame(R, columns=criteria_cols, index=df_hotels[alt_col])
    df_Y = pd.DataFrame(Y, columns=criteria_cols, index=df_hotels[alt_col])
    df_ideal = pd.DataFrame([A_plus, A_minus], columns=criteria_cols, index=["A+ (Ideal Positif)", "A- (Ideal Negatif)"])

    df_result = pd.DataFrame({
        "Alternatif": df_hotels[alt_col],
        "D+": D_plus,
        "D-": D_minus,
        "Skor_V": V
    }).sort_values("Skor_V", ascending=False).reset_index(drop=True)
    df_result.insert(0, "Ranking", df_result.index + 1)

    return divisors, df_R, df_Y, df_ideal, df_result


# --- MAIN APP ---
st.title("🏨 Sistem Pendukung Keputusan Pemilihan Hotel di Kota Solo")
st.caption("Metode: **TOPSIS** | Sumber data: **Trip.com** (periode menginap 1–2 Februari 2027)")

try:
    df_hotels, df_criteria = load_data("hotel_dataset.xlsx")
except Exception as e:
    st.error(f"Gagal membaca `hotel dataset.xlsx`: {e}")
    st.stop()

# Pastikan nama kolom atribut & bobot terbaca
attr_col = "Attribute" if "Attribute" in df_criteria.columns else "Atribute"
weight_col = "Weight" if "Weight" in df_criteria.columns else "Weigth"

criteria_cols = list(df_hotels.columns[1:])
types = df_criteria[attr_col].astype(str).tolist()
default_weights = df_criteria[weight_col].astype(float).tolist()

# --- SIDEBAR BOBOT ---
st.sidebar.header("⚙️ Pengaturan Bobot Kriteria")
st.sidebar.write("Geser slider sesuai prioritasmu. Total bobot otomatis dinormalisasi ke **100%**.")

raw_weights = []
for i, row in df_criteria.iterrows():
    label = f"{row['Code']} - {row['Name_Criteria']} ({row[attr_col]})"
    val = st.sidebar.slider(
        label,
        min_value=0.0,
        max_value=1.0,
        value=float(default_weights[i]),
        step=0.05
    )
    raw_weights.append(val)

total_raw = sum(raw_weights)
if total_raw == 0:
    st.sidebar.error("Minimal satu bobot harus lebih dari 0.")
    st.stop()

norm_weights = np.array([w / total_raw for w in raw_weights])

st.sidebar.markdown("---")
st.sidebar.subheader("Bobot Aktif (Ternormalisasi)")
for i, row in df_criteria.iterrows():
    st.sidebar.write(f"**{row['Code']}**: {norm_weights[i]*100:.1f}%")

# --- HITUNG TOPSIS ---
divisors, df_R, df_Y, df_ideal, df_result = calculate_topsis(
    df_hotels, criteria_cols, types, norm_weights
)

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["🏆 Hasil & Rekomendasi", "📋 Dataset", "🧮 Detail Perhitungan TOPSIS"])

with tab1:
    top_hotel = df_result.iloc[0]
    st.success(
        f"**Rekomendasi Terbaik (Ranking 1): {top_hotel['Alternatif']}** "
        f"dengan Skor Preferensi **$V_i$ = {top_hotel['Skor_V']:.4f}**"
    )

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.subheader("Tabel Peringkat Hotel")
        st.dataframe(
            df_result.style.format({"D+": "{:.4f}", "D-": "{:.4f}", "Skor_V": "{:.4f}"}),
            use_container_width=True,
            hide_index=True
        )

    with col2:
        st.subheader("Grafik Skor Preferensi (V)")
        fig, ax = plt.subplots(figsize=(6, 4))
        plot_df = df_result.sort_values("Skor_V", ascending=True)
        colors = ["#4CAF50" if name == top_hotel["Alternatif"] else "#607D8B" for name in plot_df["Alternatif"]]
        ax.barh(plot_df["Alternatif"], plot_df["Skor_V"], color=colors)
        ax.set_xlabel("Skor Preferensi (V)")
        ax.set_xlim(0, 1)
        for index, value in enumerate(plot_df["Skor_V"]):
            ax.text(value + 0.015, index, f"{value:.4f}", va="center", fontsize=9)
        plt.tight_layout()
        st.pyplot(fig)

with tab2:
    st.subheader("Data Alternatif Hotel (`data_hotel`)")
    st.dataframe(df_hotels, use_container_width=True, hide_index=True)

    st.subheader("Kriteria & Bobot Default (`criteria`)")
    st.dataframe(df_criteria, use_container_width=True, hide_index=True)

with tab3:
    st.subheader("1. Pembagi Normalisasi Vektor")
    st.dataframe(pd.DataFrame([divisors], columns=criteria_cols, index=["Pembagi"]).style.format("{:.4f}"), use_container_width=True)

    st.subheader("2. Matriks Normalisasi (R)")
    st.dataframe(df_R.style.format("{:.4f}"), use_container_width=True)

    st.subheader("3. Matriks Normalisasi Terbobot (Y)")
    st.dataframe(df_Y.style.format("{:.4f}"), use_container_width=True)

    st.subheader("4. Solusi Ideal Positif (A+) & Negatif (A-)")
    st.dataframe(df_ideal.style.format("{:.4f}"), use_container_width=True)

    st.subheader("5. Jarak Euclidean (D+, D-) & Skor Preferensi (V)")
    st.dataframe(
        df_result.style.format({"D+": "{:.4f}", "D-": "{:.4f}", "Skor_V": "{:.4f}"}),
        use_container_width=True,
        hide_index=True
    )