import streamlit as st
import plotly.express as px
import pandas as pd
from db import run_query

st.set_page_config(page_title="Dashboard Employees", page_icon="👔", layout="wide")

st.title("👔 Dashboard: Database 2 (Employees)")
st.caption("Analisis Sumber Daya Manusia (SDM), Struktur Departemen, dan Kompensasi Gaji Pegawai Aktif")

# --- SIDEBAR / TOP FILTER INTERAKTIF ---
st.markdown("### 🔍 Filter Interaktif")
try:
    df_dept_list = run_query("employees", "SELECT DISTINCT dept_name FROM departments ORDER BY dept_name;")
    df_title_list = run_query("employees", "SELECT DISTINCT title FROM titles WHERE to_date = '9999-01-01' ORDER BY title;")

    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])
    with col_f1:
        selected_depts = st.multiselect(
            "Filter Departemen:",
            options=df_dept_list["dept_name"].tolist(),
            default=[],
            placeholder="Semua Departemen"
        )
    with col_f2:
        gender_options = ["Semua Gender", "Laki-laki (M)", "Perempuan (F)"]
        selected_gender = st.selectbox("Filter Gender Pegawai:", options=gender_options)
    with col_f3:
        st.write("")
        st.write("")
        if st.button("🔄 Reset Filter", use_container_width=True):
            st.rerun()

    # Menyusun klausa WHERE dinamis (fokus pada pegawai & gaji aktif: to_date = '9999-01-01')
    where_clauses = ["de.to_date = '9999-01-01'", "s.to_date = '9999-01-01'"]
    params = {}

    if selected_depts:
        placeholders = ", ".join([f":dept_{i}" for i in range(len(selected_depts))])
        where_clauses.append(f"d.dept_name IN ({placeholders})")
        for i, d_name in enumerate(selected_depts):
            params[f"dept_{i}"] = d_name

    if selected_gender == "Laki-laki (M)":
        where_clauses.append("e.gender = 'M'")
    elif selected_gender == "Perempuan (F)":
        where_clauses.append("e.gender = 'F'")

    where_sql = " AND ".join(where_clauses)

    # --- BAGIAN 1: KEY PERFORMANCE INDICATORS (3 KPI UTAMA) ---
    kpi_query = f"""
    SELECT 
        COUNT(DISTINCT e.emp_no) AS total_pegawai_aktif,
        COALESCE(ROUND(AVG(s.salary), 2), 0) AS rata_rata_gaji,
        COUNT(DISTINCT d.dept_no) AS jumlah_departemen
    FROM employees e
    JOIN dept_emp de ON e.emp_no = de.emp_no
    JOIN departments d ON de.dept_no = d.dept_no
    JOIN salaries s ON e.emp_no = s.emp_no
    WHERE {where_sql};
    """
    df_kpi = run_query("employees", kpi_query, params)

    st.markdown("---")
    k1, k2, k3 = st.columns(3)
    k1.metric(
        label="👥 Total Pegawai Aktif",
        value=f"{int(df_kpi['total_pegawai_aktif'].iloc[0]):,} Pegawai"
    )
    k2.metric(
        label="💵 Rata-Rata Gaji Tahunan",
        value=f"${float(df_kpi['rata_rata_gaji'].iloc[0]):,.2f}"
    )
    k3.metric(
        label="🏢 Jumlah Departemen Terpilih",
        value=f"{int(df_kpi['jumlah_departemen'].iloc[0])} Departemen"
    )
    st.markdown("---")

    # --- BAGIAN 2: VISUALISASI DATA (3 GRAFIK INTERAKTIF) ---
    v1, v2 = st.columns(2)

    with v1:
        # Grafik 1: Bar Chart Jumlah Pegawai Aktif per Departemen
        q_dept_count = f"""
        SELECT 
            d.dept_name AS departemen,
            COUNT(DISTINCT e.emp_no) AS jumlah_pegawai,
            ROUND(AVG(s.salary), 2) AS rata_gaji
        FROM departments d
        JOIN dept_emp de ON d.dept_no = de.dept_no
        JOIN employees e ON de.emp_no = e.emp_no
        JOIN salaries s ON e.emp_no = s.emp_no
        WHERE {where_sql}
        GROUP BY d.dept_no, d.dept_name
        ORDER BY jumlah_pegawai DESC;
        """
        df_dept_count = run_query("employees", q_dept_count, params)
        fig_bar = px.bar(
            df_dept_count,
            x="jumlah_pegawai",
            y="departemen",
            orientation="h",
            title="1. Distribusi Jumlah Pegawai Aktif per Departemen",
            labels={"jumlah_pegawai": "Jumlah Pegawai", "departemen": "Departemen"},
            color="jumlah_pegawai",
            color_continuous_scale="Teal"
        )
        fig_bar.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with v2:
        # Grafik 2: Bar Chart Perbandingan Rata-Rata Gaji per Departemen
        df_dept_sal = df_dept_count.sort_values(by="rata_gaji", ascending=False)
        fig_sal = px.bar(
            df_dept_sal,
            x="departemen",
            y="rata_gaji",
            title="2. Perbandingan Rata-Rata Gaji Tahunan per Departemen (USD)",
            labels={"departemen": "Departemen", "rata_gaji": "Rata-Rata Gaji ($)"},
            color="rata_gaji",
            color_continuous_scale="Blues"
        )
        fig_sal.update_layout(showlegend=False)
        st.plotly_chart(fig_sal, use_container_width=True)

    v3, v4 = st.columns([1.1, 1.4])

    with v3:
        # Grafik 3: Line Chart Tren Perekrutan Pegawai Berdasarkan Tahun Masuk (Hire Year)
        q_hire_trend = f"""
        SELECT 
            YEAR(e.hire_date) AS tahun_masuk,
            COUNT(DISTINCT e.emp_no) AS jumlah_rekrutmen
        FROM employees e
        JOIN dept_emp de ON e.emp_no = de.emp_no
        JOIN departments d ON de.dept_no = d.dept_no
        JOIN salaries s ON e.emp_no = s.emp_no
        WHERE {where_sql}
        GROUP BY YEAR(e.hire_date)
        ORDER BY tahun_masuk ASC;
        """
        df_hire_trend = run_query("employees", q_hire_trend, params)
        fig_line = px.line(
            df_hire_trend,
            x="tahun_masuk",
            y="jumlah_rekrutmen",
            markers=True,
            title="3. Tren Historis Perekrutan Pegawai per Tahun",
            labels={"tahun_masuk": "Tahun Rekrutmen", "jumlah_rekrutmen": "Jumlah Pegawai"}
        )
        fig_line.update_traces(line_color="#0D9488", line_width=3)
        st.plotly_chart(fig_line, use_container_width=True)

    with v4:
        # --- BAGIAN 3: TABEL HASIL ANALISIS SQL ---
        st.markdown("#### 📋 Ringkasan Statistik Gaji & Jabatan Aktif")
        q_title_summary = f"""
        SELECT 
            t.title AS Jabatan,
            COUNT(DISTINCT e.emp_no) AS Jumlah_Pegawai,
            ROUND(MIN(s.salary), 2) AS Gaji_Min_USD,
            ROUND(AVG(s.salary), 2) AS Rata_Gaji_USD,
            ROUND(MAX(s.salary), 2) AS Gaji_Max_USD
        FROM titles t
        JOIN employees e ON t.emp_no = e.emp_no
        JOIN dept_emp de ON e.emp_no = de.emp_no
        JOIN departments d ON de.dept_no = d.dept_no
        JOIN salaries s ON e.emp_no = s.emp_no
        WHERE t.to_date = '9999-01-01' AND {where_sql}
        GROUP BY t.title
        ORDER BY Rata_Gaji_USD DESC;
        """
        df_title_summary = run_query("employees", q_title_summary, params)
        st.dataframe(df_title_summary, use_container_width=True, hide_index=True)

    # --- BAGIAN 4: INSIGHT UTAMA ANALISIS (3 INSIGHT) ---
    st.markdown("---")
    st.subheader("💡 Insight Utama Analisis (Employees)")
    i1, i2, i3 = st.columns(3)
    with i1:
        top_dept = df_dept_count.iloc[0]["departemen"] if not df_dept_count.empty else "-"
        top_dept_emp = df_dept_count.iloc[0]["jumlah_pegawai"] if not df_dept_count.empty else 0
        st.info(
            f"**1. Konsentrasi Tenaga Kerja Operasional**\n\n"
            f"Departemen **{top_dept}** memiliki jumlah pegawai aktif terbanyak (**{top_dept_emp:,} pegawai**), diikuti oleh Production dan Sales. "
            f"Hal ini mencerminkan fokus perusahaan pada kapabilitas rekayasa dan produksi."
        )
    with i2:
        top_pay_dept = df_dept_sal.iloc[0]["departemen"] if not df_dept_sal.empty else "-"
        top_pay_val = df_dept_sal.iloc[0]["rata_gaji"] if not df_dept_sal.empty else 0
        st.success(
            f"**2. Kesenjangan Kompensasi Antar-Departemen**\n\n"
            f"Departemen **{top_pay_dept}** mencatatkan rata-rata gaji tahunan tertinggi sebesar **${top_pay_val:,.2f}**, "
            f"sedangkan departemen berbasis layanan (Human Resources & Customer Service) berada pada rentang kompensasi yang lebih rendah."
        )
    with i3:
        st.warning(
            "**3. Siklus Ekspansi & Perlambatan Rekrutmen**\n\n"
            "Grafik tren perekrutan menunjukkan puncak ekspansi SDM pada periode **1985–1990**, diikuti penurunan bertahap hingga tahun 2000 "
            "seiring tercapainya kematangan struktur organisasi perusahaan."
        )

except Exception as e:
    st.error(f"Terjadi kesalahan koneksi ke database Employees: {e}")
    st.info("Pastikan server MySQL berjalan dan database `employees` telah diimpor dengan benar.")