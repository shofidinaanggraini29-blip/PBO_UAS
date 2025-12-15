-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 15, 2025 at 12:24 PM
-- Server version: 8.0.30
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `perpus_pbo`
--

-- --------------------------------------------------------

--
-- Table structure for table `anggota`
--

CREATE TABLE `anggota` (
  `id_anggota` int NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `nama` varchar(100) NOT NULL,
  `alamat` text,
  `no_telp` varchar(15) DEFAULT NULL,
  `jenis_kelamin` enum('Laki-laki','Perempuan') DEFAULT NULL,
  `level` enum('Karyawan','Mahasiswa') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `anggota`
--

INSERT INTO `anggota` (`id_anggota`, `username`, `password`, `nama`, `alamat`, `no_telp`, `jenis_kelamin`, `level`) VALUES
(1, 'baskara', 'bas01', 'Baskara', 'Jl Mojosongo 67', '0987653090', 'Laki-laki', 'Karyawan'),
(2, 'nadin', 'nad02', 'Nadin Amizah', 'Jl Jayabaya 20', '0856721232', 'Perempuan', 'Mahasiswa'),
(3, 'dyah', 'dyah05', 'Dyah', 'Jl. Terate', '089765456770', 'Perempuan', 'Karyawan'),
(4, 'umi', 'um03', 'Umi Nur', 'Jl Layang', '0897654237', 'Perempuan', 'Mahasiswa'),
(5, 'raim', 'raim04', 'Raim Laode', 'Jl Ketintang 06', '0876526261', 'Laki-laki', 'Mahasiswa'),
(6, 'ayu', 'ayu08', 'Ayu Putri', 'Jombang', '2840482939', 'Perempuan', 'Mahasiswa'),
(33, 'bruno', 'bru09', 'Bruno Mars', 'Jl Klotok 44', '1920752039', 'Laki-laki', 'Mahasiswa'),
(45, 'sania', 'san06', 'Sania Bimoli', 'Jl Kawi', '0826389201', 'Perempuan', 'Mahasiswa'),
(46, 'asa', 'asa01', 'Asahid', 'Jl Kamboja', '087567890989', 'Perempuan', 'Mahasiswa');

-- --------------------------------------------------------

--
-- Table structure for table `buku`
--

CREATE TABLE `buku` (
  `id_buku` int NOT NULL,
  `judul_buku` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NOT NULL,
  `penulis` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL,
  `penerbit` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci DEFAULT NULL,
  `tahun_terbit` date DEFAULT NULL,
  `jumlah_stok` int NOT NULL DEFAULT '0'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `buku`
--

INSERT INTO `buku` (`id_buku`, `judul_buku`, `penulis`, `penerbit`, `tahun_terbit`, `jumlah_stok`) VALUES
(1, 'Dasar Pemrograman Python', 'Andi P.', 'Pustaka Digital', '2023-01-15', 4),
(2, 'Basis Data', 'Fadelis', 'Polinema', '2025-10-29', 4),
(5, 'Jaringan Komputer', 'Toga', 'Granmedia', '2025-07-03', 5),
(7, 'Sisop', 'Rinanza', 'gramedia', '2023-01-01', 8),
(8, 'Inggris', 'Arifah', 'Jayapura', '2019-01-01', 9),
(9, 'Python', 'Budiantoro', 'UI', '2012-01-01', 5),
(15, 'Bumi Manusia', 'Andrean', 'Media Pustaka', '2022-07-08', 2),
(17, 'Seporsi Mie Ayam', 'Brian Khrisna', 'Gramedia', '2025-08-21', 1),
(19, 'Belok Kanan Barcelona', 'Adhitya', 'Gagasmedia', '2018-07-21', 2);

-- --------------------------------------------------------

--
-- Table structure for table `karyawan`
--

CREATE TABLE `karyawan` (
  `id_karyawan` int NOT NULL,
  `id_anggota_fk` int NOT NULL,
  `divisi` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `karyawan`
--

INSERT INTO `karyawan` (`id_karyawan`, `id_anggota_fk`, `divisi`) VALUES
(4, 1, 'Teknik Mesin'),
(7, 3, 'Manajemen');

-- --------------------------------------------------------

--
-- Table structure for table `mahasiswa`
--

CREATE TABLE `mahasiswa` (
  `id_mahasiswa` int NOT NULL,
  `id_anggota_fk` int NOT NULL,
  `prodi` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `mahasiswa`
--

INSERT INTO `mahasiswa` (`id_mahasiswa`, `id_anggota_fk`, `prodi`) VALUES
(2, 2, 'Seni Grafis'),
(3, 4, 'Keuangan'),
(4, 5, 'Akutansi'),
(13, 6, 'Teknik'),
(34, 33, 'Arsitektur'),
(35, 45, 'Desain'),
(36, 46, 'Keuangan');

-- --------------------------------------------------------

--
-- Table structure for table `peminjaman`
--

CREATE TABLE `peminjaman` (
  `id_peminjaman` int NOT NULL,
  `id_mahasiswa_fk` int NOT NULL,
  `tgl_pinjam` date NOT NULL,
  `tgl_pengembalian` date DEFAULT NULL,
  `status_pinjam` enum('Dipinjam','Dikembalikan','Terlambat') NOT NULL DEFAULT 'Dipinjam',
  `id_buku_fk` int DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `peminjaman`
--

INSERT INTO `peminjaman` (`id_peminjaman`, `id_mahasiswa_fk`, `tgl_pinjam`, `tgl_pengembalian`, `status_pinjam`, `id_buku_fk`) VALUES
(1, 2, '2025-11-30', '2025-12-01', 'Dikembalikan', 1),
(2, 2, '2025-11-30', '2025-12-13', 'Dikembalikan', 5),
(3, 2, '2025-11-30', '2025-11-30', 'Dikembalikan', 1),
(4, 2, '2025-11-30', '2025-12-01', 'Dikembalikan', 5),
(5, 3, '2025-12-01', '2025-12-01', 'Dikembalikan', 8),
(10, 3, '2025-12-01', '2025-12-15', 'Dikembalikan', 1),
(11, 3, '2025-12-01', '2025-12-02', 'Dikembalikan', 1),
(12, 3, '2025-12-01', '2025-12-01', 'Dikembalikan', 1),
(13, 3, '2025-12-01', '2025-12-01', 'Dikembalikan', 1),
(14, 2, '2025-12-02', '2025-12-15', 'Dikembalikan', 9),
(16, 2, '2025-12-02', '2025-12-12', 'Dikembalikan', 15),
(17, 2, '2025-12-10', '2025-12-15', 'Dikembalikan', 2),
(18, 2, '2025-12-10', '2025-12-13', 'Dikembalikan', 9),
(19, 2, '2025-12-13', '2025-12-13', 'Dikembalikan', 17),
(20, 2, '2025-12-13', NULL, 'Dipinjam', 17),
(21, 2, '2025-12-15', '2025-12-15', 'Dikembalikan', 19),
(22, 36, '2025-12-15', NULL, 'Dipinjam', 2),
(23, 36, '2025-12-15', NULL, 'Dipinjam', 7);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `anggota`
--
ALTER TABLE `anggota`
  ADD PRIMARY KEY (`id_anggota`),
  ADD UNIQUE KEY `username_unique` (`username`);

--
-- Indexes for table `buku`
--
ALTER TABLE `buku`
  ADD PRIMARY KEY (`id_buku`);

--
-- Indexes for table `karyawan`
--
ALTER TABLE `karyawan`
  ADD PRIMARY KEY (`id_karyawan`),
  ADD UNIQUE KEY `id_anggota_fk_unique` (`id_anggota_fk`);

--
-- Indexes for table `mahasiswa`
--
ALTER TABLE `mahasiswa`
  ADD PRIMARY KEY (`id_mahasiswa`),
  ADD UNIQUE KEY `id_anggota_fk_unique` (`id_anggota_fk`);

--
-- Indexes for table `peminjaman`
--
ALTER TABLE `peminjaman`
  ADD PRIMARY KEY (`id_peminjaman`),
  ADD KEY `fk_peminjaman_to_mahasiswa` (`id_mahasiswa_fk`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `anggota`
--
ALTER TABLE `anggota`
  MODIFY `id_anggota` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=48;

--
-- AUTO_INCREMENT for table `buku`
--
ALTER TABLE `buku`
  MODIFY `id_buku` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=21;

--
-- AUTO_INCREMENT for table `karyawan`
--
ALTER TABLE `karyawan`
  MODIFY `id_karyawan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `mahasiswa`
--
ALTER TABLE `mahasiswa`
  MODIFY `id_mahasiswa` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=37;

--
-- AUTO_INCREMENT for table `peminjaman`
--
ALTER TABLE `peminjaman`
  MODIFY `id_peminjaman` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=24;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `karyawan`
--
ALTER TABLE `karyawan`
  ADD CONSTRAINT `fk_karyawan_to_anggota` FOREIGN KEY (`id_anggota_fk`) REFERENCES `anggota` (`id_anggota`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `mahasiswa`
--
ALTER TABLE `mahasiswa`
  ADD CONSTRAINT `fk_mahasiswa_to_anggota` FOREIGN KEY (`id_anggota_fk`) REFERENCES `anggota` (`id_anggota`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `peminjaman`
--
ALTER TABLE `peminjaman`
  ADD CONSTRAINT `fk_peminjaman_to_mahasiswa` FOREIGN KEY (`id_mahasiswa_fk`) REFERENCES `mahasiswa` (`id_mahasiswa`) ON DELETE RESTRICT ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
