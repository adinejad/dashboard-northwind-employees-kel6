import streamlit as st

# Konfigurasi halaman utama
st.set_page_config(
    page_title="Database Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk mempercantik tampilan kartu dan KPI
st.markdown("""
<style>
    .main-header {
        font-size: 2.4rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
    .db-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.5rem;
        height: 100%;
        box-shadow: 0 2px 4px rgba(0,0,0,0.03);
    }
    .db-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.5rem;
    }
    .badge {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar Identitas & Navigasi
with st.sidebar:
    st.title("📊 Analytics Portal")
    st.markdown("---")
    st.subheader("👤 Identitas Pengembang")
    st.markdown("""
    - **Nama:** [Ahmad Dahlan Dinejad, Alesha Artamega Triyono, Devdareta Aster Paramitha, Geraldo Metusalah Julis]
    - **NIM:** [25031030043, 25031030086, 25031030086, 25031030096, 25031030111]
    - **Kelas:** [H / Statistika]
    - **Mata Kuliah:** [Basis Data untuk Statistika]
    """)
    st.markdown("---")
    st.info("Gunakan menu navigasi di atas untuk berpindah antara **Overview**, **Dashboard Northwind**, dan **Dashboard Employees**.")

# Header Halaman Utama
st.markdown('<div class="main-header">📊 Database Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Analisis dan Visualisasi Data Interaktif dari Dua Database Relasional (MySQL)</div>', unsafe_allow_html=True)

# Kartu Deskripsi Kedua Database
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
    <div class="db-card">
        <span class="badge">Database 1 • Trading & Supply Chain</span>
        <div class="db-title" style="margin-top: 10px;">📦 Northwind Sample Database</div>
        <p style="color: #334155; font-size: 0.95rem;">
            Database operasional perusahaan perdagangan ekspor-impor makanan dan minuman yang mencakup kategori produk, pemasok (suppliers), pelanggan global, pesanan, detail transaksi, serta jasa pengiriman (shippers).
        </p>
        <ul style="color: #475569; font-size: 0.9rem;">
            <li><strong>Versi Database:</strong> Northwind MySQL (harryho/db-samples)</li>
            <li><strong>Jumlah Tabel Utama:</strong> 11–13 Tabel Relasional</li>
            <li><strong>Fokus Analisis:</strong> Total pendapatan bersih (setelah diskon), performa kategori produk, tren pesanan bulanan, dan distribusi pelanggan per negara.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    if st.button("Northwind →", use_container_width=True, type="primary"):
        st.switch_page("pages/1_Dashboard_Northwind.py")

with col2:
    st.markdown("""
    <div class="db-card">
        <span class="badge">Database 2 • Human Resources & Payroll</span>
        <div class="db-title" style="margin-top: 10px;">👔 Employees Sample Database</div>
        <p style="color: #334155; font-size: 0.95rem;">
            Database historis Sumber Daya Manusia (SDM) berskala besar (lebih dari 300.000 data pegawai dan 2,8 juta catatan gaji) yang mencatat profil pegawai, departemen, jabatan, manajer, dan riwayat gaji tahunan.
        </p>
        <ul style="color: #475569; font-size: 0.9rem;">
            <li><strong>Versi Database:</strong> MySQL Employees DB v1.0.7</li>
            <li><strong>Jumlah Tabel Utama:</strong> 6 Tabel Relasional</li>
            <li><strong>Fokus Analisis:</strong> Distribusi pegawai aktif per departemen, perbandingan rata-rata gaji antar-departemen, tren pertumbuhan gaji, dan demografi jabatan.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    if st.button("Employees →", use_container_width=True, type="primary"):
        st.switch_page("pages/2_Dashboard_Employees.py")

st.markdown("---")

# Bagian Tujuan Proyek & Arsitektur
st.subheader("🎯 Tujuan & Ruang Lingkup Proyek")
t1, t2, t3 = st.columns(3)
with t1:
    st.info("**1. Eksplorasi Skema Relasional**\n\nMemetakan hubungan antar-tabel menggunakan *Primary Key* dan *Foreign Key* serta menyusun Entity Relationship Diagram (ERD).")
with t2:
    st.success("**2. Pengolahan Query SQL**\n\nMengekstrak data menggunakan 20 query SQL (JOIN, agregasi, CTE, filtering tanggal aktif `to_date = '9999-01-01'`) langsung dari MySQL.")
with t3:
    st.warning("**3. Visualisasi & Insight Bisnis**\n\nMenyajikan Key Performance Indicator (KPI), filter dinamis, dan grafik interaktif Plotly untuk pengambilan keputusan.")