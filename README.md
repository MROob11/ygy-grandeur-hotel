# 🏨 YGY Grandeur - Luxury Hotel Booking System

[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-orange.svg)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📖 Deskripsi Proyek

**YGY Grandeur** adalah sistem pemesanan hotel mewah berbasis web yang dibangun dengan Flask dan MySQL. Aplikasi ini menyediakan platform untuk user melakukan booking hotel luxury di Yogyakarta dengan integrasi pembayaran Xendit.

### ✨ Fitur Utama

**User Features:**

- 🏠 Katalog hotel mewah dengan detail lengkap
- 📅 Sistem booking dengan kalender interaktif
- 💳 Integrasi pembayaran Xendit (multi-channel)
- 📊 Dashboard profil user & riwayat booking
- 🔐 Autentikasi & reset password
- 📸 Upload bukti pembayaran
- 🍜 Rekomendasi kuliner Yogyakarta

**Admin Features:**

- 📈 Dashboard analytics (revenue, bookings, charts)
- ✅ Verifikasi pembayaran user
- 🏨 CRUD management hotel & kamar
- 🍽️ CRUD management kuliner
- 💰 Refund management
- 📊 Revenue tracking (monthly & total)

## 🏗️ Arsitektur

```
tentang_yogyakarta/
├── app.py                   # Entry point
├── backend/
│   ├── __init__.py          # Flask app factory
│   ├── controllers/         # Route handlers
│   ├── services/            # Business logic (Xendit, Pricing)
│   └── utils/               # Helper functions (DB, filters)
├── frontend/
│   ├── templates/           # Jinja2 templates
│   │   ├── admin/
│   │   ├── auth/
│   │   └── user/
│   └── static/              # CSS, JS, Images
├── scripts/                 # Database setup scripts
└── requirements.txt
```

**Layered Architecture:**

- **Controllers:** Request handling & routing
- **Services:** Business logic & external API integration
- **Utils:** Database connection & helper functions

## 🚀 Instalasi & Setup

### Prerequisites

- Python 3.8+
- MySQL 8.0+
- Virtual environment (recommended)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/ygy-grandeur.git
cd ygy-grandeur
```

### 2. Setup Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate  # Linux/Mac
# atau
.venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Database

Buat database MySQL:

```sql
CREATE DATABASE yogyakarta_luxury;
USE yogyakarta_luxury;
```

Import schema (lihat file di `scripts/` untuk setup tables).

### 5. Environment Variables

Buat file `.env` (copy dari `.env.example`):

```bash
cp .env.example .env
```

Edit `.env` dan isi:

```env
SECRET_KEY=your-secret-key-here
XENDIT_SECRET_KEY=xnd_development_your_key
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=yogyakarta_luxury
```

### 6. Jalankan Aplikasi

```bash
python app.py
```

Akses di: `http://127.0.0.1:5000`

## 🔒 Security Features

- ✅ **HSTS** - Force HTTPS
- ✅ **CSP** - Content Security Policy
- ✅ **Rate Limiting** - Login brute-force protection
- ✅ **Session Security** - HttpOnly, Secure, SameSite cookies
- ✅ **Password Hashing** - Werkzeug PBKDF2
- ✅ **XSS Protection** - Security headers

## 💳 Payment Integration

Menggunakan **Xendit API** untuk:

- Multiple payment channels (QRIS, Virtual Account, E-wallet)
- Auto-redirect after payment
- Transaction status tracking

## 📱 Teknologi Stack

**Backend:**

- Flask 3.0+ (Python web framework)
- PyMySQL (MySQL connector)
- Werkzeug (Security utilities)

**Frontend:**

- Jinja2 Templates
- Vanilla CSS + TailwindCSS
- Chart.js (Admin analytics)
- Flatpickr (Date picker)

**Payment:**

- Xendit API

**Database:**

- MySQL 8.0+

## 📂 Database Schema

Key tables:

- `users` - User accounts (customer & admin)
- `hotels` - Hotel properties
- `rooms` - Room types per hotel
- `bookings` - Booking records
- `payments` - Payment transactions
- `foods` - Culinary recommendations
- `reviews` - Customer reviews

## 🧪 Testing

Login credentials untuk testing:

```
Admin:
Email: admin@ygy.com
Password: admin123

User (example):
Buat account baru via /register
```

## 📝 License

MIT License - lihat file [LICENSE](LICENSE) untuk detail.

## 👨‍💻 Developer

Developed by **Arthur** - Proyek Pemrograman Web Praktikum

## 🙏 Acknowledgments

- Flask Documentation
- Xendit API Documentation
- Yogyakarta Tourism Board (data hotel)

---

⭐ **Star** repo ini jika bermanfaat!
