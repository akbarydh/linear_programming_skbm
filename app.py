import streamlit as st
import pulp
import pandas as pd

# --- 1. Konfigurasi Tampilan Web ---
st.set_page_config(
    page_title="SPK Penjadwalan Perawat",
    page_icon="🏥",
    layout="wide"
)

# Custom CSS agar tampilannya sebersih Next.js dan tidak kaku
st.markdown("""
    <style>
    .block-container { padding-top: 2rem; }
    h1 { color: #1e293b; font-weight: 800; }
    .stButton>button { background-color: #2563eb; color: white; border-radius: 12px; font-weight: bold; }
    .stButton>button:hover { background-color: #1d4ed8; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. Header Aplikasi ---
st.title("🏥 SPK Penjadwalan Kerja Perawat")
st.caption("Mengoptimalkan alokasi shift kerja mingguan (Nurse Scheduling Problem) berbasis Linear Programming.")
st.markdown("---")

# --- 3. Pembagian Kolom (Input vs Output) ---
col_input, col_output = st.columns([1, 2], gap="large")

with col_input:
    st.subheader("⚙️ Parameter Aturan")
    
    # Input Parameter menggunakan widget interaktif Streamlit
    min_per_shift = st.number_input("Min. Perawat / Shift", min_value=1, max_value=3, value=1, step=1)
    max_shift_minggu = st.number_input("Maks. Kerja Seminggu (Shift)", min_value=1, max_value=7, value=5, step=1)
    
    st.markdown("---")
    st.subheader("💰 Biaya per Shift (IDR)")
    gaji_pagi = st.number_input("Shift Pagi", value=150000, step=10000)
    gaji_siang = st.number_input("Shift Siang", value=150000, step=10000)
    gaji_malam = st.number_input("Shift Malam (Lembur)", value=250000, step=10000)
    
    # Tombol Proses
    tombol_hitung = st.button("🗓️ Generate Jadwal Optimal", use_container_width=True)

with col_output:
    if tombol_hitung:
        with st.spinner("Mencari solusi optimal via CBC Solver..."):
            
            # --- DATA MODEL & VARIABEL ---
            perawat = ["Andi", "Budi", "Cici", "Dedi", "Elsa"]
            hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
            shift = ["Pagi", "Siang", "Malam"]
            
            biaya_shift = {
                "Pagi": gaji_pagi,
                "Siang": gaji_siang,
                "Malam": gaji_malam
            }
            
            # --- FORMULASI LP ---
            model = pulp.LpProblem("Penjadwalan_Perawat", pulp.LpMinimize)
            
            # Variabel Keputusan (Binary)
            x = pulp.LpVariable.dicts("Shift", 
                                      ((p, h, s) for p in perawat for h in hari for s in shift), 
                                      cat="Binary")
            
            # Fungsi Tujuan
            model += pulp.lpSum(x[p, h, s] * biaya_shift[s] for p in perawat for h in hari for s in shift)
            
            # Kendala 1: Minimal perawat per shift
            for h in hari:
                for s in shift:
                    model += pulp.lpSum(x[p, h, s] for p in perawat) >= min_per_shift
                    
            # Kendala 2: Maksimal 1 shift sehari per perawat
            for p in perawat:
                for h in hari:
                    model += pulp.lpSum(x[p, h, s] for s in shift) <= 1
                    
            # Kendala 3: Maksimal hari kerja seminggu
            for p in perawat:
                model += pulp.lpSum(x[p, h, s] for h in hari for s in shift) <= max_shift_minggu
                
            # Jalankan Solver
            model.solve()
            
            # --- OUTPUT HASIL ---
            if pulp.LpStatus[model.status] == "Optimal":
                total_biaya = int(pulp.value(model.objective))
                
                # Desain Banner Sukses (Balon dihapus)
                st.success("🎯 Solusi Optimal Ditemukan!")
                
                # Tampilkan Total Biaya dalam bentuk Metric Widget
                st.metric(
                    label="Total Biaya Operasional / Minggu", 
                    value=f"Rp {total_biaya:,.0f}".replace(",", ".")
                )
                
                # Pembuatan struktur data tabel jadwal
                jadwal_data = {h: {s: "" for s in shift} for h in hari}
                for h in hari:
                    for s in shift:
                        staf_masuk = [f"👩‍⚕️ {p}" for p in perawat if x[p, h, s].varValue == 1]
                        jadwal_data[h][s] = " & ".join(staf_masuk) if staf_masuk else "Kosong"
                
                # Tampilkan Tabel Jadwal (Pandas DataFrame) yang interaktif dan bersih
                df_jadwal = pd.DataFrame(jadwal_data).T
                st.subheader("📋 Tabel Penjadwalan Dinas Mingguan")
                st.dataframe(df_jadwal, use_container_width=True)
                
            else:
                st.error("⚠️ Jadwal Tidak Dapat Dibuat!")
                st.warning("Kendala yang Anda masukkan terlalu ketat sehingga solver tidak menemukan solusi logis. Silakan longgarkan aturan (misal: kurangi batas minimum perawat per shift atau naikkan limit kerja mingguan).")
    else:
        # Tampilan placeholder awal sebelum tombol ditekan
        st.info("💡 **Petunjuk:** Atur kriteria aturan dinas di panel sebelah kiri, kemudian klik tombol **Generate Jadwal Optimal** untuk memproses.")