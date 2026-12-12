import streamlit as st
import plotly.express as px
import pandas as pd
from db import run_query

st.set_page_config(page_title="Dashboard Northwind", page_icon="📦", layout="wide")

st.title("📦 Dashboard: Database 1 (Northwind)")
st.caption("Analisis Penjualan Produk Perdagangan, Kategori Unggulan, dan Distribusi Negara Pelanggan")

# --- SIDEBAR / TOP FILTER INTERAKTIF ---
st.markdown("### 🔍 Filter Interaktif")
try:
    df_cat_list = run_query("northwind", "SELECT DISTINCT categoryName FROM Category ORDER BY categoryName;")
    df_country_list = run_query("northwind", "SELECT DISTINCT country FROM Customer WHERE country IS NOT NULL ORDER BY country;")

    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])
    with col_f1:
        selected_categories = st.multiselect(
            "Filter Kategori Produk:",
            options=df_cat_list["categoryName"].tolist(),
            default=[],
            placeholder="Semua Kategori Produk"
        )
    with col_f2:
        country_options = ["Semua Negara"] + df_country_list["country"].tolist()
        selected_country = st.selectbox("Filter Negara Pelanggan:", options=country_options)
    with col_f3:
        st.write("")
        st.write("")
        if st.button("🔄 Reset Filter", use_container_width=True):
            st.rerun()

    where_clauses = ["1=1"]
    params = {}

    if selected_categories:
        placeholders = ", ".join([f":cat_{i}" for i in range(len(selected_categories))])
        where_clauses.append(f"cat.categoryName IN ({placeholders})")
        for i, c_name in enumerate(selected_categories):
            params[f"cat_{i}"] = c_name

    if selected_country != "Semua Negara":
        where_clauses.append("c.country = :country")
        params["country"] = selected_country

    where_sql = " AND ".join(where_clauses)

    # --- BAGIAN 1: KEY PERFORMANCE INDICATORS (3 KPI UTAMA) ---
    kpi_query = f"""
    SELECT 
        COALESCE(SUM(od.unitPrice * od.quantity * (1 - od.discount)), 0) AS total_penjualan,
        COUNT(DISTINCT o.orderId) AS total_pesanan,
        COUNT(DISTINCT c.custId) AS total_pelanggan
    FROM SalesOrder o
    JOIN OrderDetail od ON o.orderId = od.orderId
    JOIN Product p ON od.productId = p.productId
    JOIN Category cat ON p.categoryId = cat.categoryId
    JOIN Customer c ON o.custId = c.custId
    WHERE {where_sql};
    """
    df_kpi = run_query("northwind", kpi_query, params)

    st.markdown("---")
    k1, k2, k3 = st.columns(3)
    k1.metric(
        label="💵 Total Penjualan Bersih (Net Sales)",
        value=f"${float(df_kpi['total_penjualan'].iloc[0]):,.2f}"
    )
    k2.metric(
        label="🧾 Total Pesanan (Orders)",
        value=f"{int(df_kpi['total_pesanan'].iloc[0]):,} Pesanan"
    )
    k3.metric(
        label="🏢 Total Pelanggan Aktif",
        value=f"{int(df_kpi['total_pelanggan'].iloc[0]):,} Pelanggan"
    )
    st.markdown("---")

    # --- BAGIAN 2: VISUALISASI DATA (3 GRAFIK INTERAKTIF) ---
    v1, v2 = st.columns(2)

    with v1:
        q_cat_sales = f"""
        SELECT 
            cat.categoryName AS kategori,
            SUM(od.quantity) AS unit_terjual,
            ROUND(SUM(od.unitPrice * od.quantity * (1 - od.discount)), 2) AS total_penjualan
        FROM Category cat
        JOIN Product p ON cat.categoryId = p.categoryId
        JOIN OrderDetail od ON p.productId = od.productId
        JOIN SalesOrder o ON od.orderId = o.orderId
        JOIN Customer c ON o.custId = c.custId
        WHERE {where_sql}
        GROUP BY cat.categoryId, cat.categoryName
        ORDER BY total_penjualan DESC;
        """
        df_cat_sales = run_query("northwind", q_cat_sales, params)
        fig_bar = px.bar(
            df_cat_sales,
            x="total_penjualan",
            y="kategori",
            orientation="h",
            title="1. Total Penjualan Berdasarkan Kategori Produk (USD)",
            labels={"total_penjualan": "Penjualan Bersih ($)", "kategori": "Kategori Produk"},
            color="total_penjualan",
            color_continuous_scale="Blues"
        )
        fig_bar.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)

    with v2:
        q_trend = f"""
        SELECT 
            DATE_FORMAT(o.orderDate, '%Y-%m') AS bulan_order,
            COUNT(DISTINCT o.orderId) AS jumlah_order,
            ROUND(SUM(od.unitPrice * od.quantity * (1 - od.discount)), 2) AS nilai_penjualan
        FROM SalesOrder o
        JOIN OrderDetail od ON o.orderId = od.orderId
        JOIN Product p ON od.productId = p.productId
        JOIN Category cat ON p.categoryId = cat.categoryId
        JOIN Customer c ON o.custId = c.custId
        WHERE o.orderDate IS NOT NULL AND {where_sql}
        GROUP BY DATE_FORMAT(o.orderDate, '%Y-%m')
        ORDER BY bulan_order ASC;
        """
        df_trend = run_query("northwind", q_trend, params)
        fig_line = px.line(
            df_trend,
            x="bulan_order",
            y="nilai_penjualan",
            markers=True,
            title="2. Tren Nilai Penjualan Bulanan (USD)",
            labels={"bulan_order": "Periode (Tahun-Bulan)", "nilai_penjualan": "Penjualan ($)"}
        )
        fig_line.update_traces(line_color="#1D4ED8", line_width=2.5)
        st.plotly_chart(fig_line, use_container_width=True)

    v3, v4 = st.columns([1.1, 1.4])

    with v3:
        q_shipper = f"""
        SELECT 
            s.companyName AS jasa_pengiriman,
            COUNT(DISTINCT o.orderId) AS jumlah_pengiriman
        FROM Shipper s
        JOIN SalesOrder o ON s.shipperId = o.shipperId
        JOIN OrderDetail od ON o.orderId = od.orderId
        JOIN Product p ON od.productId = p.productId
        JOIN Category cat ON p.categoryId = cat.categoryId
        JOIN Customer c ON o.custId = c.custId
        WHERE {where_sql}
        GROUP BY s.shipperId, s.companyName
        ORDER BY jumlah_pengiriman DESC;
        """
        df_shipper = run_query("northwind", q_shipper, params)
        fig_donut = px.pie(
            df_shipper,
            names="jasa_pengiriman",
            values="jumlah_pengiriman",
            hole=0.45,
            title="3. Proporsi Distribusi Pesanan per Jasa Ekspedisi"
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with v4:
        st.markdown("#### 📋 Top 10 Pelanggan Utama Berdasarkan Nilai Transaksi")
        q_top_cust = f"""
        SELECT 
            c.companyName AS Nama_Perusahaan,
            c.country AS Negara,
            COUNT(DISTINCT o.orderId) AS Jumlah_Order,
            SUM(od.quantity) AS Total_Unit,
            ROUND(SUM(od.unitPrice * od.quantity * (1 - od.discount)), 2) AS Total_Belanja_USD
        FROM Customer c
        JOIN SalesOrder o ON c.custId = o.custId
        JOIN OrderDetail od ON o.orderId = od.orderId
        JOIN Product p ON od.productId = p.productId
        JOIN Category cat ON p.categoryId = cat.categoryId
        WHERE {where_sql}
        GROUP BY c.custId, c.companyName, c.country
        ORDER BY Total_Belanja_USD DESC
        LIMIT 10;
        """
        df_top_cust = run_query("northwind", q_top_cust, params)
        st.dataframe(df_top_cust, use_container_width=True, hide_index=True)

    # --- BAGIAN 4: INSIGHT UTAMA ANALISIS (3 INSIGHT) ---
    st.markdown("---")
    st.subheader("💡 Insight Utama Analisis (Northwind)")
    i1, i2, i3 = st.columns(3)
    with i1:
        top_cat = df_cat_sales.iloc[0]["kategori"] if not df_cat_sales.empty else "-"
        top_cat_val = df_cat_sales.iloc[0]["total_penjualan"] if not df_cat_sales.empty else 0
        st.info(
            f"**1. Dominasi Kategori Produk Unggulan**\n\n"
            f"Kategori **{top_cat}** mencatatkan penjualan bersih tertinggi sebesar **${top_cat_val:,.2f}**. "
            f"Perusahaan perlu menjaga ketersediaan stok pemasok utama pada kategori Beverages dan Dairy Products."
        )
    with i2:
        top_cust = df_top_cust.iloc[0]["Nama_Perusahaan"] if not df_top_cust.empty else "-"
        top_cust_val = df_top_cust.iloc[0]["Total_Belanja_USD"] if not df_top_cust.empty else 0
        st.success(
            f"**2. Konsentrasi Pelanggan B2B Utama**\n\n"
            f"Pelanggan **{top_cust}** menjadi kontributor transaksi terbesar dengan nilai **${top_cust_val:,.2f}**. "
            f"Program loyalitas dan kontrak pasokan jangka panjang sangat disarankan bagi pelanggan Top-10."
        )
    with i3:
        top_ship = df_shipper.iloc[0]["jasa_pengiriman"] if not df_shipper.empty else "-"
        st.warning(
            f"**3. Efisiensi Mitra Logistik**\n\n"
            f"Mitra ekspedisi **{top_ship}** menangani porsi pengiriman pesanan terbesar. "
            f"Evaluasi biaya angkut (Freight) antar-mitra logistik dapat mengoptimalkan margin keuntungan distribusi."
        )

except Exception as e:
    st.error(f"Terjadi kesalahan koneksi ke database Northwind: {e}")
    st.info("Pastikan server MySQL berjalan dan kredensial di `.env` sudah sesuai.")