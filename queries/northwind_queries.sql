-- ============================================================================
-- KUMPULAN 10 QUERY SQL ANALISIS DATABASE 1: NORTHWIND
-- mencakup JOIN, Agregasi (COUNT, SUM, AVG, MIN, MAX), GROUP BY, ORDER BY,
-- WHERE, HAVING, Subquery, dan Common Table Expression (CTE).
-- ============================================================================

-- Query 1: KPI Utama (Total Penjualan Bersih, Total Pesanan, Total Pelanggan)
SELECT 
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_penjualan_bersih,
    COUNT(DISTINCT o.OrderID) AS total_pesanan,
    COUNT(DISTINCT o.CustomerID) AS total_pelanggan_aktif,
    ROUND(AVG(o.Freight), 2) AS rata_rata_ongkos_kirim
FROM Orders o
JOIN `Order Details` od ON o.OrderID = od.OrderID;

-- Query 2: Total Penjualan dan Unit Terjual per Kategori Produk
SELECT 
    cat.CategoryName AS kategori_produk,
    COUNT(DISTINCT p.ProductID) AS jumlah_produk,
    SUM(od.Quantity) AS total_unit_terjual,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_penjualan_usd
FROM Categories cat
JOIN Products p ON cat.CategoryID = p.CategoryID
JOIN `Order Details` od ON p.ProductID = od.ProductID
GROUP BY cat.CategoryID, cat.CategoryName
ORDER BY total_penjualan_usd DESC;

-- Query 3: Tren Penjualan Bersih dan Jumlah Pesanan Bulanan
SELECT 
    DATE_FORMAT(o.OrderDate, '%Y-%m') AS periode_bulan,
    COUNT(DISTINCT o.OrderID) AS jumlah_pesanan,
    SUM(od.Quantity) AS unit_terjual,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_penjualan_usd
FROM Orders o
JOIN `Order Details` od ON o.OrderID = od.OrderID
WHERE o.OrderDate IS NOT NULL
GROUP BY DATE_FORMAT(o.OrderDate, '%Y-%m')
ORDER BY periode_bulan ASC;

-- Query 4: Top 10 Pelanggan Utama Berdasarkan Nilai Belanja
SELECT 
    c.CustomerID,
    c.CompanyName AS nama_perusahaan,
    c.Country AS negara,
    COUNT(DISTINCT o.OrderID) AS jumlah_order,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_belanja_usd
FROM Customers c
JOIN Orders o ON c.CustomerID = o.CustomerID
JOIN `Order Details` od ON o.OrderID = od.OrderID
GROUP BY c.CustomerID, c.CompanyName, c.Country
ORDER BY total_belanja_usd DESC
LIMIT 10;

-- Query 5: Distribusi Penjualan Berdasarkan Negara Pelanggan (Top 10 Negara)
SELECT 
    c.Country AS negara,
    COUNT(DISTINCT c.CustomerID) AS jumlah_pelanggan,
    COUNT(DISTINCT o.OrderID) AS jumlah_pesanan,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_penjualan_usd
FROM Customers c
JOIN Orders o ON c.CustomerID = o.CustomerID
JOIN `Order Details` od ON o.OrderID = od.OrderID
GROUP BY c.Country
ORDER BY total_penjualan_usd DESC
LIMIT 10;

-- Query 6: Proporsi Penggunaan Jasa Ekspedisi (Shippers) dan Total Biaya Kirim
SELECT 
    s.ShipperID,
    s.CompanyName AS jasa_pengiriman,
    COUNT(o.OrderID) AS total_pengiriman,
    ROUND(SUM(o.Freight), 2) AS total_biaya_kirim_usd,
    ROUND(AVG(o.Freight), 2) AS rata_biaya_kirim_usd
FROM Shippers s
JOIN Orders o ON s.ShipperID = o.ShipVia
GROUP BY s.ShipperID, s.CompanyName
ORDER BY total_pengiriman DESC;

-- Query 7: Top 10 Produk Terlaris dengan Pendapatan di Atas $20,000 (Menggunakan HAVING)
SELECT 
    p.ProductID,
    p.ProductName AS nama_produk,
    cat.CategoryName AS kategori,
    SUM(od.Quantity) AS unit_terjual,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS pendapatan_produk_usd
FROM Products p
JOIN Categories cat ON p.CategoryID = cat.CategoryID
JOIN `Order Details` od ON p.ProductID = od.ProductID
GROUP BY p.ProductID, p.ProductName, cat.CategoryName
HAVING SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) > 20000
ORDER BY pendapatan_produk_usd DESC
LIMIT 10;

-- Query 8: Performa Karyawan Penjualan (Employees Northwind)
SELECT 
    e.EmployeeID,
    CONCAT(e.FirstName, ' ', e.LastName) AS nama_sales,
    e.Title AS jabatan,
    COUNT(DISTINCT o.OrderID) AS jumlah_order_ditangani,
    ROUND(SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)), 2) AS total_omzet_usd
FROM Employees e
JOIN Orders o ON e.EmployeeID = o.EmployeeID
JOIN `Order Details` od ON o.OrderID = od.OrderID
GROUP BY e.EmployeeID, nama_sales, e.Title
ORDER BY total_omzet_usd DESC;

-- Query 9: Analisis Kinerja Pemasok (Suppliers) Menggunakan CTE
WITH SupplierSalesCTE AS (
    SELECT 
        sup.SupplierID,
        sup.CompanyName AS nama_pemasok,
        sup.Country AS negara_asal,
        COUNT(DISTINCT p.ProductID) AS jumlah_produk_dipasok,
        SUM(od.UnitPrice * od.Quantity * (1 - od.Discount)) AS kontribusi_penjualan
    FROM Suppliers sup
    JOIN Products p ON sup.SupplierID = p.SupplierID
    JOIN `Order Details` od ON p.ProductID = od.ProductID
    GROUP BY sup.SupplierID, sup.CompanyName, sup.Country
)
SELECT 
    nama_pemasok,
    negara_asal,
    jumlah_produk_dipasok,
    ROUND(kontribusi_penjualan, 2) AS kontribusi_penjualan_usd
FROM SupplierSalesCTE
ORDER BY kontribusi_penjualan_usd DESC
LIMIT 10;

-- Query 10: Deteksi Produk dengan Stok di Bawah ReorderLevel (Peringatan Restock)
SELECT 
    p.ProductID,
    p.ProductName AS nama_produk,
    cat.CategoryName AS kategori,
    p.UnitsInStock AS stok_tersedia,
    p.UnitsOnOrder AS dalam_pemesanan,
    p.ReorderLevel AS batas_minimal_stok
FROM Products p
JOIN Categories cat ON p.CategoryID = cat.CategoryID
WHERE p.Discontinued = 0 AND p.UnitsInStock <= p.ReorderLevel
ORDER BY p.UnitsInStock ASC;