# 📞 Customer Service Performance Evaluation App

Aplikasi analisis performa customer service yang komprehensif berbasis AI untuk mengevaluasi kualitas interaksi CS-Customer melalui transkrip percakapan.

## 🎯 Fitur Utama

### 📊 Analisis Multi-Dimensi
- **Analisis Sentimen & Emosi**: Mendeteksi suasana emosional dan emosi spesifik dalam percakapan
- **Evaluasi Kesopanan**: Mengukur tingkat kesantunan bahasa dan etika komunikasi CS
- **Deteksi Empati**: Menganalisis kepedulian dan pemahaman CS terhadap masalah customer
- **Dinamika Percakapan**: Menganalisis pola interaksi, turn-taking, dan dominasi percakapan

### 🎨 Dashboard Interaktif
- **Real-time Analysis**: Proses analisis otomatis dan cepat
- **Visualisasi Interaktif**: Chart dan grafik dengan Plotly untuk insight yang mudah dipahami
- **Metrik Komprehensif**: Skor dan rating untuk setiap aspek evaluasi
- **Rekomendasi Actionable**: Saran konkret untuk peningkatan performa

### 🔧 Format Fleksibel
- **Multi-format Support**: Mendukung berbagai format transkrip
- **Smart Parsing**: Deteksi otomatis pembicara (CS vs Customer)
- **Timestamp Support**: Mendukung transkrip dengan timestamp

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. **Clone repository**
```bash
git clone <repository-url>
cd app-evaluasi
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run aplikasi**
```bash
streamlit run app.py
```

4. **Akses aplikasi**
Buka browser dan kunjungi `http://localhost:8501`

## 📋 Format Transkrip yang Didukung

### Format Standar
```
CS: Selamat pagi, ada yang bisa saya bantu?
Customer: Pagi, saya ada keluhan mengenai pesanan saya.
CS: Baik, bisa sebutkan nomor pesanannya?
Customer: Nomor pesanan saya 12345.
```

### Format dengan Timestamp
```
00:00
Selamat siang dengan saya Fani, ini dengan Bapak siapa saya berbicara?

00:20
Dengan Bapak Saruwandi, mau diganti kartunya mau ke jaringan 4G.

00:42
Baik Bapak, saya bantu cekkan dulu registrasi kartunya ya.
```

## 🏗️ Struktur Proyek

```
app-evaluasi/
├── 📄 app.py                    # Main Streamlit application
├── 📋 requirements.txt          # Python dependencies
├── 📖 README.md                 # Project documentation
├── 🛠️ utils/
│   ├── __init__.py
│   └── text_processing.py       # Text parsing dan preprocessing
├── 🔍 analysis/
│   ├── __init__.py
│   ├── sentiment.py             # Analisis sentiment & emosi
│   ├── politeness.py            # Analisis kesopanan
│   ├── empathy.py               # Analisis empati
│   └── dynamics.py              # Analisis dinamika percakapan
└── 📁 data/
    └── sample_transcript.txt     # Sample transkrip untuk testing
```

## 📊 Metrik Evaluasi

### 1. Analisis Sentimen (Sentiment Analysis)
- **Skor Sentimen**: Range -1 (sangat negatif) hingga +1 (sangat positif)
- **Deteksi Emosi**: Identifikasi emosi spesifik (senang, marah, sedih, dll.)
- **Confidence Level**: Tingkat kepercayaan analisis

### 2. Evaluasi Kesopanan (Politeness Analysis)
- **Kategori Kesopanan**: Sangat Sopan, Sopan, Cukup Sopan, Kurang Sopan, Tidak Sopan
- **Elemen Kesopanan**: Salam, kata sopan, panggilan hormat, ungkapan maaf
- **Skor Kesopanan**: 0-1 (semakin tinggi semakin sopan)

### 3. Deteksi Empati (Empathy Analysis)
- **Level Empati**: Sangat Empatik, Empatik, Cukup Empatik, Kurang Empatik, Tidak Empatik
- **Indikator Empati**: Pemahaman, kepedulian, validasi perasaan, dukungan emosional
- **Skor Empati**: 0-1 (semakin tinggi semakin empatik)

### 4. Dinamika Percakapan (Conversation Dynamics)
- **Turn-taking Pattern**: Pola pergantian bicara
- **Talk-Listen Ratio**: Rasio bicara CS vs Customer
- **Interactivity Score**: Tingkat interaktivitas percakapan
- **Response Quality**: Kualitas respons terhadap pertanyaan

## 🎯 Use Cases

### 1. Quality Assurance
- Evaluasi rutin performa CS
- Monitoring konsistensi layanan
- Identifikasi area perbaikan

### 2. Training & Development
- Assessment kemampuan CS baru
- Identifikasi kebutuhan training
- Tracking progress improvement

### 3. Performance Management
- KPI measurement untuk CS
- Benchmarking performa tim
- Data-driven performance review

### 4. Customer Experience Enhancement
- Analisis kepuasan customer
- Identifikasi pain points
- Optimalisasi customer journey

## 📈 Sample Output

```
📊 Hasil Analisis
┌─────────────────┬──────────────┬─────────────┐
│ Metrik          │ Skor         │ Kategori    │
├─────────────────┼──────────────┼─────────────┤
│ Sentimen        │ +0.75        │ 😊 Positif  │
│ Kesopanan       │ 0.85/1.0     │ 🌟 Sangat   │
│ Empati          │ 0.72/1.0     │ ❤️ Empatik   │
│ Dinamika        │ 0.68/1.0     │ 💬 Baik     │
└─────────────────┴──────────────┴─────────────┘

💡 Rekomendasi:
• Pertahankan tingkat kesopanan yang sudah excellent
• Tingkatkan validasi perasaan customer untuk empati yang lebih baik
• Optimalkan pergantian bicara untuk interaksi yang lebih dinamis
```

## 🛠️ Development

### Adding New Analysis Modules

1. Buat file baru di folder `analysis/`
2. Implement function dengan signature:
   ```python
   def analyze_new_metric(text_or_conversation):
       return {
           'score': float,  # 0-1 range
           'category': str,
           'details': dict,
           'recommendations': list
       }
   ```
3. Import dan integrasikan di `app.py`

### Customizing UI

- Modify CSS styling di `app.py`
- Add new chart types menggunakan Plotly
- Customize metrics display

## 🐛 Troubleshooting

### Common Issues

**1. File tidak bisa diparse**
- Pastikan encoding file UTF-8
- Cek format transkrip sesuai dengan yang didukung

**2. Error saat install dependencies**
- Update pip: `pip install --upgrade pip`
- Install secara individual jika ada konflik

**3. Aplikasi tidak bisa diakses**
- Pastikan port 8501 tidak digunakan aplikasi lain
- Cek firewall settings

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Contributing

1. Fork the project
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 Support

Untuk pertanyaan atau dukungan, silakan:
- Create issue di GitHub
- Contact: [your-email@domain.com]

---

**Made with ❤️ for better customer service evaluation**
