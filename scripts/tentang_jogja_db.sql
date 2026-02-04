-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Jan 16, 2026 at 01:30 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `tentang_jogja_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `bookings`
--

CREATE TABLE `bookings` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `hotel_id` int(11) DEFAULT NULL,
  `room_id` int(11) DEFAULT NULL,
  `check_in` date NOT NULL,
  `check_out` date NOT NULL,
  `total_price` decimal(10,2) DEFAULT NULL,
  `status` enum('pending','confirmed','cancelled','SUCCESS') DEFAULT 'pending'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `bookings`
--

INSERT INTO `bookings` (`id`, `user_id`, `hotel_id`, `room_id`, `check_in`, `check_out`, `total_price`, `status`) VALUES
(25, 3, 1, 1, '2026-01-10', '2026-01-11', 750000.00, 'SUCCESS'),
(26, 3, 1, 1, '2026-01-08', '2026-01-09', 750000.00, 'SUCCESS'),
(27, 1, 1, 1, '2024-12-25', '2024-12-27', 1500000.00, 'SUCCESS');

-- --------------------------------------------------------

--
-- Table structure for table `foods`
--

CREATE TABLE `foods` (
  `id` int(11) NOT NULL,
  `name` varchar(255) NOT NULL,
  `price_range` varchar(100) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `image_filename` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `foods`
--

INSERT INTO `foods` (`id`, `name`, `price_range`, `description`, `image_filename`) VALUES
(1, 'Gudeg Yu Djum', 'Rp 30.000 - Rp 100.000', 'Kuliner ikonik Jogja dengan nangka muda manis yang dimasak berjam-jam dan enak.', 'gudeg-yu-djum-cover.jpg'),
(2, 'Bakpia Pathok 25', 'Rp 25.000 - Rp 50.000', 'Oleh-oleh khas Jogja dengan isian kacang hijau yang lembut dan kulit rapuh.', 'bakpi_pathok.jpg'),
(3, 'ayam goreng candisari', 'Rp 30.000 - Rp 100.000', 'Kuliner nangka muda paling ikonik di Yogyakarta. Dimasak dengan tungku kayu selama belasan jam untuk menghasilkan rasa manis gurih yang meresap sempurna.', 'ayam_goreng.jpg'),
(4, 'bakmi jogja', 'Rp 25.000 - Rp 60.000', 'Camilan khas Jogja dengan isian kacang hijau lembut. Tekstur kulitnya yang rapuh dan aroma panggangan yang khas menjadikannya buah tangan utama.', 'bakmi.jpg'),
(5, 'Sate Klatak Pak Bari', 'Rp 40.000 - Rp 90.000', 'Sate kambing muda yang dibakar menggunakan jeruji besi sepeda. Metode unik ini membuat daging matang merata hingga ke bagian dalam dengan rasa gurih alami.', 'sate-klathak-jogja.jpg'),
(6, 'Kopi Joss Lik Man', 'Rp 10.000 - Rp 25.000', 'Sensasi minum kopi hitam yang dicelupkan bara arang panas. Memberikan aroma unik dan dipercaya menetralisir kafein bagi penikmat kopi di malam hari.', 'angkringan_lik_man.jpg'),
(7, 'Gudeg Postman', '20k - 50k', 'Enak sekali', 'gudeg.jpg');

-- --------------------------------------------------------

--
-- Table structure for table `hotels`
--

CREATE TABLE `hotels` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `price_per_night` decimal(10,2) NOT NULL,
  `image_filename` varchar(255) NOT NULL,
  `location` varchar(100) DEFAULT NULL,
  `map_url` text DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `hotels`
--

INSERT INTO `hotels` (`id`, `name`, `description`, `price_per_night`, `image_filename`, `location`, `map_url`) VALUES
(1, 'Hotel Postman Updated', 'Deskripsi baru', 600000.00, 'hotel_baru.jpg', 'Kaliurang, Yogyakarta', 'https://maps.google.com/...'),
(2, 'The Phoenix Hotel', 'Hotel bergaya kolonial klasik dengan fasilitas bintang lima di jantung kota.', 1800000.00, 'phoenix_hotel.jpg', 'Malioboro, Yogyakarta', 'None'),
(3, 'Hyatt Regency Yogyakarta', 'Resor eksklusif dengan desain candi yang menawarkan ketenangan spiritual.', 1900000.00, 'hyat_regency.jpg', 'Borobudur Area', 'None'),
(4, 'Royal Ambarrukmo Yogyakarta', 'Penginapan mewah dengan pemandangan Gunung Merapi yang megah dan udara sejuk.', 1990800.00, 'royal_ambarukmo.jpg', 'Kaliurang, Yogyakarta', 'None'),
(5, 'Yogyakarta Marriott Hotel', 'Hotel bergaya kolonial klasik dengan fasilitas bintang lima di jantung kota.', 2066694.00, 'marriot_hotel.jpg', 'Malioboro, Yogyakarta', 'None'),
(6, 'Hotel Tentrem Yogyakarta', 'Resor eksklusif dengan desain candi yang menawarkan ketenangan spiritual.', 2134384.00, 'tentrem_hotel.jpg', 'Borobudur Area', 'None'),
(7, 'Mustika Yogyakarta Resort & Spa', 'Penginapan mewah dengan pemandangan Gunung Merapi yang megah dan udara sejuk.', 1154756.00, 'sheraton-14.jpg', 'Kaliurang, Yogyakarta', 'None'),
(8, 'Plataran Borobudur', 'Hotel bergaya kolonial klasik dengan fasilitas bintang lima di jantung kota.', 4396722.00, 'plataran_borobudur.jpg', 'Malioboro, Yogyakarta', 'None'),
(11, 'The Manohara Hotel Yogyakarta', 'hotel nyaman dan aman', 15000000.00, 'hotel_1.jpg', NULL, ' src=\"https://www.google.com/maps/d/embed?mid=1PCRcA9hAJ4InEg9PVnVKLlrEzIE_E8g&ehbc=2E312F\"'),
(13, 'Hotel Postman', 'Fasilitas lengkap', 500000.00, 'hotel1.jpg', NULL, 'https://maps.google.com/...');

-- --------------------------------------------------------

--
-- Table structure for table `payments`
--

CREATE TABLE `payments` (
  `id` int(11) NOT NULL,
  `booking_id` int(11) DEFAULT NULL,
  `method` enum('bank_transfer','e_wallet') NOT NULL,
  `amount` decimal(10,2) DEFAULT NULL,
  `payment_status` enum('pending','success') DEFAULT 'pending',
  `payment_date` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `payments`
--

INSERT INTO `payments` (`id`, `booking_id`, `method`, `amount`, `payment_status`, `payment_date`) VALUES
(25, 25, '', 750000.00, 'success', '2026-01-07 17:34:20'),
(26, 26, '', 750000.00, 'success', '2026-01-07 22:05:41'),
(27, 27, '', 1500000.00, 'success', '2026-01-08 02:23:43');

-- --------------------------------------------------------

--
-- Table structure for table `reviews`
--

CREATE TABLE `reviews` (
  `id` int(11) NOT NULL,
  `author` varchar(100) NOT NULL,
  `content` text NOT NULL,
  `rating` int(11) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `image_filename` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `reviews`
--

INSERT INTO `reviews` (`id`, `author`, `content`, `rating`, `created_at`, `image_filename`) VALUES
(2, 'Arthur', 'hotel mewah bersih dan nyaman\r\n', 5, '2026-01-05 17:30:45', '20260106_003045_review.jpg'),
(3, 'edot', 'tempatnya nyaman dan estetik', 4, '2026-01-05 17:39:48', '20260106_003948_1.jpg'),
(4, 'delta', 'bagus dan enak\r\n', 3, '2026-01-05 17:40:25', '20260106_004025_hotel_1.jpg'),
(5, 'delta', 'tempatnya nyaman cocok untuk keluarga\r\n', 5, '2026-01-05 17:48:04', '20260106_004804_Berapa-Orang-dalam-1-Kamar-Hotel.jpg'),
(6, 'intan', 'hotelnya bagus nayman untuk keluarga', 5, '2026-01-06 13:23:22', '20260106_202322_review.jpg'),
(7, 'Budi Traveler', 'Tempatnya sangat nyaman dan dekat dengan pusat kuliner!', 5, '2026-01-08 02:22:46', 'review_jogja.jpg');

-- --------------------------------------------------------

--
-- Table structure for table `rooms`
--

CREATE TABLE `rooms` (
  `id` int(11) NOT NULL,
  `hotel_id` int(11) DEFAULT NULL,
  `room_name` varchar(100) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `price_per_night` decimal(10,2) DEFAULT NULL,
  `image_filename` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `rooms`
--

INSERT INTO `rooms` (`id`, `hotel_id`, `room_name`, `description`, `price_per_night`, `image_filename`) VALUES
(1, 1, 'Superior Room', 'Kamar nyaman bagus dengan pemandangan kota dan fasilitas lengkap.', 750000.00, 'kamar_amanjiwo.jpg'),
(2, 1, 'Deluxe Room Twin', 'Termasuk sarapan untuk 2 orang dengan kasur twin yang luas.', 890000.00, 'amanjiwo-suite-bedroom.jpg'),
(3, 2, 'Luxury Suite', 'Kamar mewah dengan akses balkon pribadi dan bathtub.', 1500000.00, 'the-phoenix-12.jpg');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('user','admin') DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `phone` varchar(20) DEFAULT NULL,
  `address` text DEFAULT NULL,
  `full_name` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `email`, `password`, `role`, `created_at`, `phone`, `address`, `full_name`) VALUES
(1, 'Admin', 'budi.baru@gmail.com', 'scrypt:32768:8:1$NARFG4WQ0wDNJrmS$d314a810e500a9dd1dc4d6a3b3bfb4707f37a63aa3fe4fd6d4e34d356a95bcd6e0dc569f5732763e385c719431dacd80326e6646b64429a5841f7cb94475ce55', 'admin', '2026-01-02 08:00:35', '081222333444', 'Jl. Malioboro No. 10, Yogyakarta', 'Budi Santoso'),
(3, 'Mukhtar Fadhlurrohman', 'mukhtar@gmail.com', 'scrypt:32768:8:1$wZFEx8JoLrlE1SWl$ab5930d07f96aeaf8821dc3c6eb5b10c7e39c99f694531348ea3496e916017b0f8874384c3d94031e50d5ab0fcecb2fabcdedd5fef2e7dc0b8cc757960eca4ed', 'user', '2026-01-07 14:26:04', '088123131312', 'trini,trihanggo yogyakarta', 'Mukhtar Fadhlurrohman'),
(4, 'mbejul', 'bejul@gmail.com', 'scrypt:32768:8:1$AavCEehsKkKa0tah$c78c72978ab804d588848b909329cab659da86a8ab8a29271ccad74f3b90035046fb7f9040d05d09c2664e464f4c9d79e4be4108ba642de714b9853765962800', 'user', '2026-01-07 15:46:55', '088123123', 'kliran, klaten', 'mbejul gaming'),
(5, 'delta', 'delta@gmail.com', 'scrypt:32768:8:1$6TwVi0llMliOI39C$dffb436b1d5f149cdf637522e654ab7232823d4ea16a97eb256f55f954c1b2d04f2ab0dd538fe863bb7b9e8c165ae46d90829470e260d02009bb6100fc9a48b0', 'user', '2026-01-07 22:14:40', '1231231312', 'trini', 'delta ayub'),
(6, 'james arthur', 'arthur@gmail.com', 'scrypt:32768:8:1$DQ6G6g1cY1uzQJiS$91cf8c1038f6a6fb5d9a4d78a9642be36966396a0574fa08399d7a9f9b29756ac4bc745b488a36038e19103513cee74d18876432bb0c5ea696109938b94fd8f5', 'user', '2026-01-08 01:58:06', NULL, NULL, NULL);

--
-- Indexes for dumped tables
--

--
-- Indexes for table `bookings`
--
ALTER TABLE `bookings`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `hotel_id` (`hotel_id`);

--
-- Indexes for table `foods`
--
ALTER TABLE `foods`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `hotels`
--
ALTER TABLE `hotels`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `payments`
--
ALTER TABLE `payments`
  ADD PRIMARY KEY (`id`),
  ADD KEY `booking_id` (`booking_id`);

--
-- Indexes for table `reviews`
--
ALTER TABLE `reviews`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `rooms`
--
ALTER TABLE `rooms`
  ADD PRIMARY KEY (`id`),
  ADD KEY `hotel_id` (`hotel_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `bookings`
--
ALTER TABLE `bookings`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=28;

--
-- AUTO_INCREMENT for table `foods`
--
ALTER TABLE `foods`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `hotels`
--
ALTER TABLE `hotels`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=14;

--
-- AUTO_INCREMENT for table `payments`
--
ALTER TABLE `payments`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=28;

--
-- AUTO_INCREMENT for table `reviews`
--
ALTER TABLE `reviews`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `rooms`
--
ALTER TABLE `rooms`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=7;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `bookings`
--
ALTER TABLE `bookings`
  ADD CONSTRAINT `bookings_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  ADD CONSTRAINT `bookings_ibfk_2` FOREIGN KEY (`hotel_id`) REFERENCES `hotels` (`id`);

--
-- Constraints for table `payments`
--
ALTER TABLE `payments`
  ADD CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`booking_id`) REFERENCES `bookings` (`id`);

--
-- Constraints for table `rooms`
--
ALTER TABLE `rooms`
  ADD CONSTRAINT `rooms_ibfk_1` FOREIGN KEY (`hotel_id`) REFERENCES `hotels` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
