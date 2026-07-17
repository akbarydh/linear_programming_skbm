import streamlit as st
import pandas as pd
import numpy as np
from scipy.optimize import linprog
import plotly.express as px

st.set_page_config(
    page_title="Distribusi Logistik Nasional",
    page_icon="🚚",
    layout="wide"
)

st.title("🚚 Sistem Pendukung Keputusan Distribusi Logistik Nasional")
st.caption("Optimasi Distribusi Barang Menggunakan Linear Programming")

st.info("""
### Latar Belakang

Pemerintah atau perusahaan logistik sering memiliki beberapa gudang distribusi
yang harus melayani kebutuhan barang di berbagai kota.

Permasalahan yang muncul adalah bagaimana menentukan jumlah pengiriman dari setiap
gudang ke setiap kota agar seluruh kebutuhan terpenuhi dengan biaya distribusi
serendah mungkin.

Sistem ini menggunakan metode Linear Programming untuk membantu menentukan
rencana distribusi yang optimal.
""")

with st.expander("📘 Model Linear Programming"):

    st.markdown("""
### Fungsi Tujuan

Meminimalkan total biaya distribusi:

**Min Z = Σ (Biaya × Jumlah Pengiriman)**

### Kendala

1. Total pengiriman dari gudang tidak boleh melebihi kapasitas gudang.
2. Kebutuhan setiap kota harus terpenuhi.
3. Jumlah pengiriman tidak boleh bernilai negatif.

Model ini termasuk dalam kasus **Transportation Problem** pada Linear Programming.
""")

st.markdown("---")

with st.form("logistik_form"):

    st.subheader("📦 Kapasitas Gudang")

    st.caption(
        "Masukkan jumlah barang yang tersedia pada masing-masing gudang. "
        "Satuan yang digunakan adalah ton."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        jakarta = st.number_input(
            "Gudang Jakarta (Ton)",
            min_value=0,
            value=500
        )

    with c2:
        surabaya = st.number_input(
            "Gudang Surabaya (Ton)",
            min_value=0,
            value=400
        )

    with c3:
        medan = st.number_input(
            "Gudang Medan (Ton)",
            min_value=0,
            value=300
        )

    st.markdown("---")

    st.subheader("🏙️ Kebutuhan Kota Tujuan")

    st.caption(
        "Masukkan jumlah barang yang dibutuhkan oleh masing-masing kota tujuan. "
        "Satuan yang digunakan adalah ton."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        bandung = st.number_input(
            "Bandung (Ton)",
            min_value=0,
            value=250
        )

    with c2:
        semarang = st.number_input(
            "Semarang (Ton)",
            min_value=0,
            value=300
        )

    with c3:
        makassar = st.number_input(
            "Makassar (Ton)",
            min_value=0,
            value=350
        )

    with c4:
        balikpapan = st.number_input(
            "Balikpapan (Ton)",
            min_value=0,
            value=300
        )

    st.markdown("---")

    st.subheader("💰 Matriks Biaya Distribusi")

    st.caption(
        "Biaya pengiriman untuk setiap ton barang dari gudang ke kota tujuan. "
        "Satuan yang digunakan adalah ribu rupiah per ton."
    )

    biaya_df = pd.DataFrame(
        {
            "Bandung": [100, 140, 180],
            "Semarang": [120, 100, 200],
            "Makassar": [300, 180, 350],
            "Balikpapan": [250, 160, 300]
        },
        index=["Jakarta", "Surabaya", "Medan"]
    )

    st.dataframe(
        biaya_df,
        use_container_width=True
    )

    submit = st.form_submit_button(
        "🚀 Jalankan Optimasi"
    )

if submit:

    supply = np.array([
        jakarta,
        surabaya,
        medan
    ])

    demand = np.array([
        bandung,
        semarang,
        makassar,
        balikpapan
    ])

    if supply.sum() < demand.sum():

        st.error(
            "Total kapasitas gudang lebih kecil daripada total kebutuhan kota."
        )

        st.stop()

    cost = np.array([
        100, 120, 300, 250,
        140, 100, 180, 160,
        180, 200, 350, 300
    ])

    A_ub = [
        [1,1,1,1,0,0,0,0,0,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,0,0,0,0,0,0,0,1,1,1,1]
    ]

    b_ub = [
        supply[0],
        supply[1],
        supply[2]
    ]

    A_eq = [
        [1,0,0,0,1,0,0,0,1,0,0,0],
        [0,1,0,0,0,1,0,0,0,1,0,0],
        [0,0,1,0,0,0,1,0,0,0,1,0],
        [0,0,0,1,0,0,0,1,0,0,0,1]
    ]

    b_eq = demand

    result = linprog(
        cost,
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=(0, None),
        method="highs"
    )

    if result.success:

        allocation = result.x.reshape(3, 4)

        result_df = pd.DataFrame(
            allocation,
            index=[
                "Jakarta",
                "Surabaya",
                "Medan"
            ],
            columns=[
                "Bandung",
                "Semarang",
                "Makassar",
                "Balikpapan"
            ]
        )

        total_cost = result.fun

        st.success("Optimasi distribusi berhasil dilakukan.")

        m1, m2, m3 = st.columns(3)

        with m1:
            st.metric(
                "Total Kapasitas",
                f"{supply.sum():,.0f} Ton"
            )

        with m2:
            st.metric(
                "Total Kebutuhan",
                f"{demand.sum():,.0f} Ton"
            )

        with m3:
            st.metric(
                "Biaya Distribusi Minimum",
                f"Rp {total_cost:,.0f} Ribu"
            )

        st.markdown("---")

        st.subheader("📊 Rencana Distribusi Optimal")

        st.caption(
            "Tabel berikut menunjukkan jumlah barang yang harus dikirim "
            "dari setiap gudang ke setiap kota tujuan."
        )

        st.dataframe(
            result_df.round(2),
            use_container_width=True
        )

        chart_df = (
            result_df
            .reset_index()
            .melt(
                id_vars="index",
                var_name="Kota Tujuan",
                value_name="Jumlah Pengiriman"
            )
            .rename(
                columns={"index": "Gudang"}
            )
        )

        fig = px.bar(
            chart_df,
            x="Gudang",
            y="Jumlah Pengiriman",
            color="Kota Tujuan",
            title="Distribusi Barang dari Setiap Gudang"
        )

        # REVISI: Spasi indentasi di sini sudah disamakan/dirapikan
        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("📖 Interpretasi Hasil & Analisis Cerdas")

        # Membuat pemetaan kapasitas awal agar mudah dihitung sisanya
        initial_supply = {
            "Jakarta": supply[0],
            "Surabaya": supply[1],
            "Medan": supply[2]
        }

        pemanfaatan_teks = []
        
        for gudang in result_df.index:
            total_kirim = result_df.loc[gudang].sum()
            kapasitas_awal = initial_supply[gudang]
            sisa = kapasitas_awal - total_kirim

            if total_kirim > 0:
                pemanfaatan_teks.append(
                    f"- **Gudang {gudang}:** Mengirim **{total_kirim:.0f} Ton** barang. "
                    f"(Sisa kapasitas di gudang: {sisa:.0f} Ton dari total {kapasitas_awal:.0f} Ton)."
                )
            else:
                pemanfaatan_teks.append(
                    f"- **Gudang {gudang}:** 🔴 **Tidak Beroperasi (0 Ton)**. "
                    f"Seluruh kapasitas {kapasitas_awal:.0f} Ton sengaja tidak digunakan."
                )

        interpretasi_gudang = "\n".join(pemanfaatan_teks)

        # Logika Analisis Kritis Otomatis
        total_supply_val = supply.sum()
        total_demand_val = demand.sum()
        selisih = total_supply_val - total_demand_val

        if selisih > 0:
            analisis_kritis = f"""
**💡 Analisis Sistem (Unbalanced Transportation Problem):**
Total kapasitas gudang ({total_supply_val:,.0f} Ton) ternyata **lebih besar {selisih:,.0f} Ton** dibandingkan total kebutuhan seluruh kota ({total_demand_val:,.0f} Ton). 

Sistem secara cerdas mengambil keputusan untuk menyisakan kapasitas (idle capacity) sebesar **{selisih:,.0f} Ton** pada gudang-gudang yang dinilai memiliki ongkos distribusi paling mahal. Keputusan mengistirahatkan sebagian/seluruh kapasitas gudang tertentu ini adalah **solusi paling optimal** agar semua kota tetap menerima pasokan penuh, namun perusahaan bisa menghemat pengeluaran hingga mencapai biaya terendah yaitu **Rp {total_cost:,.0f} Ribu**.
            """
        elif selisih == 0:
            analisis_kritis = f"""
**💡 Analisis Sistem (Balanced Transportation Problem):**
Total kapasitas gudang ({total_supply_val:,.0f} Ton) **sama persis** dengan total permintaan. Sistem telah membagi habis seluruh barang ke kota-kota tujuan dengan kombinasi rute paling efisien untuk mencapai biaya minimum **Rp {total_cost:,.0f} Ribu**.
            """
        else:
            analisis_kritis = ""

        st.info(
            f"""
### Ringkasan Eksekutif

Seluruh pesanan kota sebesar **{total_demand_val:,.0f} Ton** berhasil terpenuhi dengan 
menghasilkan Total Biaya Distribusi paling minimum sebesar **Rp {total_cost:,.0f} Ribu**.

### Rincian Pemanfaatan Gudang

{interpretasi_gudang}

### Kesimpulan Akhir

{analisis_kritis}
"""
        )

    else:

        st.error(
            "Optimasi gagal dilakukan. Pastikan angka yang dimasukkan rasional."
        )