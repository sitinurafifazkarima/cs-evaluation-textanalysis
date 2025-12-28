# 🏷️ Fitur Klasifikasi Percakapan CS

## Overview
Aplikasi CS Evaluation sekarang dilengkapi dengan fitur **Klasifikasi Percakapan Otomatis** menggunakan Google Gemini AI yang dapat mengidentifikasi kategori masalah customer secara otomatis.

## 🎯 Kategori Klasifikasi

### 1. **Registrasi Kartu Baru**
- Customer ingin mendaftar atau mengaktifkan kartu perdana baru
- Keywords: "daftar", "registrasi", "kartu baru", "buat kartu", "aktivasi baru"
- Prioritas: **Sedang - Pelanggan Baru**

### 2. **Ganti Kartu Hilang/Rusak**
- Customer kehilangan kartu atau kartu mengalami kerusakan
- Keywords: "hilang", "rusak", "ganti kartu", "patah", "tidak bisa digunakan"
- Prioritas: **Tinggi - Layanan Terganggu**

### 3. **Upgrade Kartu 3G ke 4G/5G**
- Customer ingin mengupgrade dari teknologi 3G ke 4G atau 5G
- Keywords: "upgrade", "3g", "4g", "5g", "pindah jaringan", "ubah jaringan"
- Prioritas: **Sedang - Peningkatan Layanan**

### 4. **Selain Itu**
- Masalah atau keperluan lain di luar kategori utama
- Default kategori jika tidak cocok dengan kategori lain
- Prioritas: **Bervariasi - Tergantung Masalah**

## 🤖 Teknologi AI

### Google Gemini API
- Menggunakan model `gemini-pro` untuk analisis NLP
- Memberikan confidence score (0-100%)
- Menyertakan reasoning dan analisis konteks
- Fallback ke metode keyword-based jika API tidak tersedia

### Dual-Method Classification
1. **Primary**: Google Gemini AI dengan NLP context analysis
2. **Fallback**: Keyword-based classification untuk reliability

## ⚙️ Setup & Konfigurasi

### 1. Install Dependencies
```bash
pip install google-generativeai
```

### 2. Setup Google API Key
1. Kunjungi [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Login dengan akun Google
3. Klik "Create API Key"
4. Copy API Key yang dihasilkan
5. Masukkan di sidebar aplikasi atau set environment variable:
   ```bash
   export GOOGLE_API_KEY="your_api_key_here"
   ```

### 3. Jalankan Aplikasi
```bash
streamlit run app.py
```

## 📊 Hasil Klasifikasi

### Informasi yang Ditampilkan:
- **Kategori Masalah**: Hasil klasifikasi utama
- **Tingkat Kepercayaan**: Confidence score dalam persentase
- **Prioritas**: Level prioritas penanganan
- **Kata Kunci Ditemukan**: Keywords yang mempengaruhi klasifikasi
- **Alasan Klasifikasi**: Penjelasan mengapa dikategorikan demikian
- **Analisis Konteks**: Analisis mendalam terhadap konteks percakapan

### Confidence Level:
- **80-100%**: 🎯 Klasifikasi dengan kepercayaan tinggi
- **60-79%**: ⚠️ Klasifikasi dengan kepercayaan sedang
- **0-59%**: ❓ Klasifikasi dengan kepercayaan rendah

## 📝 Contoh File Demo

### File Contoh Tersedia:
1. `contoh_ganti_kartu.txt` - Demo kategori "Ganti Kartu Hilang/Rusak"
2. `contoh_registrasi_baru.txt` - Demo kategori "Registrasi Kartu Baru"
3. `contoh_upgrade_kartu.txt` - Demo kategori "Upgrade Kartu 3G ke 4G/5G"

### Format File Input:
```
CS: Selamat pagi, dengan saya Fani dari customer service. Ada yang bisa saya bantu?
Customer: Selamat pagi, saya mau ganti kartu saya karena hilang kemarin.
CS: Baik pak, saya bantu untuk penggantian kartu yang hilang...
```

## 🔧 Troubleshooting

### Kemungkinan Error:
1. **Google API Key belum diset**
   - Solusi: Set API Key di sidebar atau environment variable

2. **API Key tidak valid atau expired**
   - Solusi: Generate API Key baru di Google AI Studio

3. **Koneksi internet bermasalah**
   - Solusi: Periksa koneksi internet dan firewall

4. **Quota API Gemini habis**
   - Solusi: Tunggu reset quota atau upgrade plan

### Mode Fallback:
Jika API Gemini tidak tersedia, sistem otomatis menggunakan metode keyword-based classification sebagai backup.

## 🚀 Integration dengan Performance Analysis

Hasil klasifikasi terintegrasi dengan sistem evaluasi CS:
- Muncul di dashboard utama sebelum analisis detail
- Membantu konteks dalam memberikan rekomendasi
- Memberikan insight tambahan untuk perbaikan layanan

## 📈 Manfaat Bisnis

### Untuk Management:
- **Monitoring Kategori**: Identifikasi jenis masalah yang paling sering
- **Resource Planning**: Alokasi CS berdasarkan kategori prioritas
- **Performance Tracking**: Monitor performa CS per kategori masalah

### Untuk CS:
- **Context Awareness**: CS mendapat gambaran jenis masalah dengan cepat
- **Preparation**: Persiapan tools dan informasi yang tepat
- **Quality Assurance**: Evaluasi konsistensi penanganan per kategori

### Untuk Customer:
- **Faster Resolution**: Penanganan lebih cepat karena CS siap dengan konteks
- **Consistent Service**: Standarisasi penanganan per kategori masalah
- **Better Experience**: Pengalaman yang lebih personal dan sesuai kebutuhan

---

**Catatan**: Fitur ini merupakan enhancement dari sistem evaluasi CS yang sudah ada, tidak menggantikan analisis compliance, empathy, politeness, sentiment, dan dynamics yang sudah terintegrasi.