import streamlit as st
import pandas as pd
import numpy as np
from scipy.optimize import linprog
import plotly.express as px

st.set_page_config(
    page_title="SPK Alokasi Anggaran Universitas",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Sistem Pendukung Keputusan Alokasi Anggaran Universitas")
st.caption("Optimasi Alokasi Anggaran Menggunakan Linear Programming")

st.info(
    """
    **Latar Belakang**

    Universitas memiliki keterbatasan anggaran dalam mendanai berbagai program strategis,
    seperti laboratorium, penelitian, beasiswa, infrastruktur, dan pelatihan dosen.

    Oleh karena itu, diperlukan Sistem Pendukung Keputusan (SPK) yang mampu membantu
    pimpinan universitas menentukan alokasi anggaran secara optimal sehingga manfaat
    institusional yang diperoleh dapat dimaksimalkan dengan tetap memperhatikan
    batasan anggaran yang tersedia.
    """
)

with st.expander("📚 Model Linear Programming"):

    st.markdown("""
    ### Fungsi Tujuan

    Memaksimalkan total manfaat institusional:

    **Max Z = b₁x₁ + b₂x₂ + b₃x₃ + b₄x₄ + b₅x₅**

    dimana:

    - x₁ = Dana Laboratorium
    - x₂ = Dana Penelitian
    - x₃ = Dana Beasiswa
    - x₄ = Dana Infrastruktur
    - x₅ = Dana Pelatihan Dosen

    ### Kendala

    Total alokasi tidak boleh melebihi anggaran:

    **x₁ + x₂ + x₃ + x₄ + x₅ ≤ Total Anggaran**

    serta harus memenuhi batas minimum dan maksimum yang telah ditentukan.
    """)

st.markdown("---")

programs = [
    "Laboratorium",
    "Penelitian",
    "Beasiswa",
    "Infrastruktur",
    "Pelatihan Dosen"
]

with st.form("budget_form"):

    st.subheader("💰 Total Anggaran")

    st.caption(
        "Masukkan total dana yang tersedia untuk seluruh program strategis universitas. "
        "Satuan yang digunakan adalah **Miliar Rupiah**. "
        "Contoh: 10 berarti Rp10 Miliar."
    )

    total_budget = st.number_input(
        "Total Anggaran (Miliar Rupiah)",
        min_value=1.0,
        value=10.0,
        step=1.0
    )

    st.markdown("---")

    st.subheader("📈 Indeks Manfaat Strategis")

    st.caption(
        "Menunjukkan tingkat prioritas atau manfaat suatu program terhadap pencapaian tujuan universitas. "
        "Gunakan skala 1–10. Semakin tinggi nilainya, semakin diprioritaskan oleh sistem."
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        b1 = st.number_input(
            "Laboratorium",
            min_value=1.0,
            max_value=10.0,
            value=9.0
        )

    with c2:
        b2 = st.number_input(
            "Penelitian",
            min_value=1.0,
            max_value=10.0,
            value=10.0
        )

    with c3:
        b3 = st.number_input(
            "Beasiswa",
            min_value=1.0,
            max_value=10.0,
            value=8.0
        )

    with c4:
        b4 = st.number_input(
            "Infrastruktur",
            min_value=1.0,
            max_value=10.0,
            value=7.0
        )

    with c5:
        b5 = st.number_input(
            "Pelatihan Dosen",
            min_value=1.0,
            max_value=10.0,
            value=6.0
        )

    st.markdown("---")

    st.subheader("📋 Minimum Alokasi")

    st.caption(
        "Dana minimum yang wajib diberikan agar program tetap dapat berjalan. "
        "Satuan: **Miliar Rupiah**."
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        min1 = st.number_input("Min Laboratorium", value=1.0)

    with c2:
        min2 = st.number_input("Min Penelitian", value=1.0)

    with c3:
        min3 = st.number_input("Min Beasiswa", value=1.0)

    with c4:
        min4 = st.number_input("Min Infrastruktur", value=0.5)

    with c5:
        min5 = st.number_input("Min Pelatihan", value=0.5)

    st.markdown("---")

    st.subheader("🚧 Maksimum Alokasi")

    st.caption(
        "Batas maksimum dana yang dapat dialokasikan ke suatu program berdasarkan "
        "kapasitas penyerapan anggaran atau kebijakan universitas. "
        "Satuan: **Miliar Rupiah**."
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        max1 = st.number_input("Max Laboratorium", value=3.0)

    with c2:
        max2 = st.number_input("Max Penelitian", value=4.0)

    with c3:
        max3 = st.number_input("Max Beasiswa", value=3.0)

    with c4:
        max4 = st.number_input("Max Infrastruktur", value=2.0)

    with c5:
        max5 = st.number_input("Max Pelatihan", value=2.0)

    st.info(
        """
        **Cara Kerja Sistem**

        Sistem akan mencari kombinasi alokasi dana yang menghasilkan
        **nilai manfaat institusional maksimum** dengan tetap memenuhi:

        - Total dana tidak melebihi anggaran yang tersedia.
        - Setiap program memenuhi batas minimum alokasi.
        - Setiap program tidak melebihi batas maksimum alokasi.
        """
    )

    submit = st.form_submit_button("🚀 Jalankan Optimasi")

if submit:

    benefits = np.array([
        b1, b2, b3, b4, b5
    ])

    mins = np.array([
        min1, min2, min3, min4, min5
    ])

    maxs = np.array([
        max1, max2, max3, max4, max5
    ])

    if np.any(mins > maxs):
        st.error(
            "Minimum alokasi tidak boleh lebih besar dari maksimum alokasi."
        )
        st.stop()

    if mins.sum() > total_budget:
        st.error(
            "Total minimum alokasi melebihi total anggaran yang tersedia."
        )
        st.stop()

    c = -benefits

    A_ub = [[1, 1, 1, 1, 1]]
    b_ub = [total_budget]

    bounds = list(zip(mins, maxs))

    result = linprog(
        c,
        A_ub=A_ub,
        b_ub=b_ub,
        bounds=bounds,
        method="highs"
    )

    if result.success:

        allocation = result.x

        total_benefit = np.dot(
            allocation,
            benefits
        )

        result_df = pd.DataFrame({
            "Program": programs,
            "Indeks Manfaat Strategis": benefits,
            "Alokasi Optimal (Miliar Rp)": allocation.round(2)
        })

        best_program = result_df.loc[
            result_df["Alokasi Optimal (Miliar Rp)"].idxmax(),
            "Program"
        ]

        st.success("✅ Optimasi berhasil dilakukan")

        st.markdown("---")

        k1, k2, k3 = st.columns(3)

        with k1:
            st.metric(
                "Total Anggaran",
                f"Rp {total_budget:.2f} M"
            )

        with k2:
            st.metric(
                "Total Nilai Manfaat",
                f"{total_benefit:.2f}"
            )

        with k3:
            st.metric(
                "Program Prioritas",
                best_program
            )

        st.subheader("📊 Hasil Optimasi")

        st.dataframe(
            result_df,
            use_container_width=True
        )

        result_df["Kontribusi Manfaat"] = (
            result_df["Indeks Manfaat Strategis"]
            * result_df["Alokasi Optimal (Miliar Rp)"]
        )

        col1, col2 = st.columns(2)

        with col1:

            fig_pie = px.pie(
                result_df,
                names="Program",
                values="Alokasi Optimal (Miliar Rp)",
                title="Distribusi Anggaran"
            )

            st.plotly_chart(
                fig_pie,
                use_container_width=True
            )

        with col2:

            fig_bar = px.bar(
                result_df,
                x="Program",
                y="Kontribusi Manfaat",
                title="Kontribusi Manfaat per Program"
            )

            st.plotly_chart(
                fig_bar,
                use_container_width=True
            )

        st.subheader("📖 Interpretasi Hasil")

        st.info(
            f"""
            Berdasarkan hasil optimasi Linear Programming, dengan total anggaran
            sebesar **Rp {total_budget:.2f} miliar**, universitas disarankan
            memberikan alokasi terbesar kepada program **{best_program}**.

            Kombinasi alokasi yang dihasilkan mampu memberikan
            **Total Nilai Manfaat sebesar {total_benefit:.2f}** dengan tetap
            memenuhi seluruh batas minimum dan maksimum yang telah ditentukan.
            """
        )

    else:
        st.error("Optimasi gagal dijalankan.")