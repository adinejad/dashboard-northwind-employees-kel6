-- ============================================================================
-- KUMPULAN 10 QUERY SQL ANALISIS DATABASE 2: EMPLOYEES
-- mencakup JOIN, Agregasi (COUNT, SUM, AVG, MIN, MAX), GROUP BY, ORDER BY,
-- WHERE, HAVING, Subquery, dan Common Table Expression (CTE).
-- Catatan: to_date = '9999-01-01' menandakan status/gaji/jabatan aktif saat ini.
-- ============================================================================

-- Query 1: KPI Utama (Total Pegawai Aktif, Rata-Rata Gaji Aktif, Jumlah Departemen)
SELECT 
    COUNT(DISTINCT e.emp_no) AS total_pegawai_aktif,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji_usd,
    (SELECT COUNT(*) FROM departments) AS jumlah_departemen
FROM employees e
JOIN salaries s ON e.emp_no = s.emp_no
WHERE s.to_date = '9999-01-01';

-- Query 2: Distribusi Pegawai Aktif dan Rata-Rata Gaji per Departemen
SELECT 
    d.dept_no,
    d.dept_name AS nama_departemen,
    COUNT(DISTINCT de.emp_no) AS jumlah_pegawai_aktif,
    ROUND(MIN(s.salary), 2) AS gaji_minimum,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji,
    ROUND(MAX(s.salary), 2) AS gaji_maksimum
FROM departments d
JOIN dept_emp de ON d.dept_no = de.dept_no
JOIN salaries s ON de.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01' AND s.to_date = '9999-01-01'
GROUP BY d.dept_no, d.dept_name
ORDER BY jumlah_pegawai_aktif DESC;

-- Query 3: Analisis Komposisi Gender dan Rata-Rata Gaji per Gender
SELECT 
    e.gender,
    COUNT(DISTINCT e.emp_no) AS jumlah_pegawai,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji_usd
FROM employees e
JOIN salaries s ON e.emp_no = s.emp_no
WHERE s.to_date = '9999-01-01'
GROUP BY e.gender;

-- Query 4: Statistik Gaji Berdasarkan Jabatan Aktif (Titles)
SELECT 
    t.title AS jabatan,
    COUNT(DISTINCT t.emp_no) AS jumlah_pegawai,
    ROUND(MIN(s.salary), 2) AS gaji_terendah,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji,
    ROUND(MAX(s.salary), 2) AS gaji_tertinggi
FROM titles t
JOIN salaries s ON t.emp_no = s.emp_no
WHERE t.to_date = '9999-01-01' AND s.to_date = '9999-01-01'
GROUP BY t.title
ORDER BY rata_rata_gaji DESC;

-- Query 5: Tren Historis Perekrutan Pegawai Berdasarkan Tahun Masuk (Hire Date)
SELECT 
    YEAR(hire_date) AS tahun_rekrutmen,
    COUNT(emp_no) AS jumlah_pegawai_direkrut
FROM employees
GROUP BY YEAR(hire_date)
ORDER BY tahun_rekrutmen ASC;

-- Query 6: Daftar Manajer Departemen Aktif Beserta Gaji Saat Ini
SELECT 
    d.dept_name AS departemen,
    e.emp_no,
    CONCAT(e.first_name, ' ', e.last_name) AS nama_manajer,
    e.gender,
    dm.from_date AS menjabat_sejak,
    s.salary AS gaji_saat_ini_usd
FROM dept_manager dm
JOIN departments d ON dm.dept_no = d.dept_no
JOIN employees e ON dm.emp_no = e.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE dm.to_date = '9999-01-01' AND s.to_date = '9999-01-01'
ORDER BY s.salary DESC;

-- Query 7: Departemen dengan Rata-Rata Gaji di Atas $70,000 (Menggunakan HAVING)
SELECT 
    d.dept_name AS departemen,
    COUNT(DISTINCT de.emp_no) AS total_staf,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji_usd
FROM departments d
JOIN dept_emp de ON d.dept_no = de.dept_no
JOIN salaries s ON de.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01' AND s.to_date = '9999-01-01'
GROUP BY d.dept_name
HAVING AVG(s.salary) > 70000
ORDER BY rata_rata_gaji_usd DESC;

-- Query 8: Top 15 Pegawai Aktif dengan Gaji Tertinggi
SELECT 
    e.emp_no,
    CONCAT(e.first_name, ' ', e.last_name) AS nama_pegawai,
    d.dept_name AS departemen,
    t.title AS jabatan,
    s.salary AS gaji_tahunan_usd
FROM employees e
JOIN dept_emp de ON e.emp_no = de.emp_no
JOIN departments d ON de.dept_no = d.dept_no
JOIN titles t ON e.emp_no = t.emp_no
JOIN salaries s ON e.emp_no = s.emp_no
WHERE de.to_date = '9999-01-01' 
  AND t.to_date = '9999-01-01' 
  AND s.to_date = '9999-01-01'
ORDER BY s.salary DESC
LIMIT 15;

-- Query 9: Analisis Kenaikan Gaji Pegawai (Gaji Awal vs Gaji Terkini) Menggunakan CTE
WITH FirstSalaryCTE AS (
    SELECT emp_no, MIN(from_date) AS tgl_awal
    FROM salaries
    GROUP BY emp_no
),
SalaryGrowthCTE AS (
    SELECT 
        f.emp_no,
        s_awal.salary AS gaji_awal,
        s_akhir.salary AS gaji_terkini,
        (s_akhir.salary - s_awal.salary) AS selisih_kenaikan
    FROM FirstSalaryCTE f
    JOIN salaries s_awal ON f.emp_no = s_awal.emp_no AND f.tgl_awal = s_awal.from_date
    JOIN salaries s_akhir ON f.emp_no = s_akhir.emp_no AND s_akhir.to_date = '9999-01-01'
)
SELECT 
    e.emp_no,
    CONCAT(e.first_name, ' ', e.last_name) AS nama_pegawai,
    sg.gaji_awal,
    sg.gaji_terkini,
    sg.selisih_kenaikan,
    ROUND((sg.selisih_kenaikan / sg.gaji_awal) * 100, 1) AS persentase_kenaikan
FROM SalaryGrowthCTE sg
JOIN employees e ON sg.emp_no = e.emp_no
ORDER BY sg.selisih_kenaikan DESC
LIMIT 15;

-- Query 10: Distribusi Masa Kerja (Tenure) Pegawai Aktif Berdasarkan Kelompok Tahun
SELECT 
    CASE 
        WHEN TIMESTAMPDIFF(YEAR, e.hire_date, '2002-08-01') < 10 THEN '< 10 Tahun'
        WHEN TIMESTAMPDIFF(YEAR, e.hire_date, '2002-08-01') BETWEEN 10 AND 14 THEN '10 - 14 Tahun'
        ELSE '15+ Tahun'
    END AS kelompok_masa_kerja,
    COUNT(DISTINCT e.emp_no) AS jumlah_pegawai,
    ROUND(AVG(s.salary), 2) AS rata_rata_gaji_usd
FROM employees e
JOIN salaries s ON e.emp_no = s.emp_no
WHERE s.to_date = '9999-01-01'
GROUP BY kelompok_masa_kerja
ORDER BY rata_rata_gaji_usd DESC;