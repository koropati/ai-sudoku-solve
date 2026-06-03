# AI Sudoku Solver

Aplikasi Python untuk menyelesaikan game Sudoku di smartphone Android secara otomatis menggunakan AI dan Computer Vision.

## Fitur

- ✓ Koneksi otomatis ke smartphone via ADB (Android Debug Bridge)
- ✓ Capture screenshot dari game sudoku
- ✓ Parsing board sudoku menggunakan OCR (Tesseract)
- ✓ Solving sudoku menggunakan algoritma backtracking
- ✓ Input otomatis ke game via simulasi tap

## Persyaratan

### Hardware
- Komputer/Laptop dengan Python 3.6+
- Smartphone Android dengan USB port
- Kabel USB untuk koneksi data

### Software
- Python 3.6 atau lebih baru
- ADB (Android Debug Bridge)
- Tesseract OCR (untuk parsing)

## Instalasi

### 1. Setup Python Environment

```bash
# Clone atau download project
cd c:\Users\Dewok\Documents\Python\ai-sudoku-solve

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install ADB

#### Windows:
```bash
# Download dari Android SDK
# Atau gunakan package manager
choco install android-sdk

# Atau setup langsung dari Android Studio
# Android Studio → SDK Manager → Platform Tools
```

#### Mac:
```bash
brew install android-platform-tools
```

#### Linux:
```bash
sudo apt-get install adb
```

### 3. Install Tesseract OCR

#### Windows:
1. Download installer dari: https://github.com/UB-Mannheim/tesseract/wiki
2. Install ke lokasi default atau custom
3. Update `TESSERACT_CMD` di `config.py` jika menggunakan custom path

#### Mac:
```bash
brew install tesseract
```

#### Linux:
```bash
sudo apt-get install tesseract-ocr
```

## Penggunaan

### Setup Smartphone

1. **Hubungkan smartphone ke komputer dengan kabel USB**
2. **Aktifkan USB Debugging:**
   - Buka Settings → About phone
   - Tap "Build number" 7x untuk unlock Developer options
   - Go to Developer options → Enable "USB Debugging"
3. **Izinkan koneksi ADB** (pilih "Always allow")

### Jalankan Program

```bash
# Test koneksi terlebih dahulu
python quick_test.py

# Jalankan main program
python main.py
```

### Workflow

1. Program akan mendeteksi device yang terhubung
2. Ambil screenshot dari layar sudoku
3. Parse board dari screenshot (atau input manual)
4. Solve sudoku menggunakan algoritma
5. Input hasil ke game secara otomatis
6. Simpan screenshot hasil akhir

## Struktur File

```
ai-sudoku-solve/
├── main.py                 # Orkestrasi alur utama
├── config.py               # Konfigurasi terpusat (path, koordinat, timing)
├── adb_controller.py       # Kontrol device via ADB (screenshot & tap)
├── sudoku_solver.py        # Algoritma solver + validasi board
├── ocr_parser.py           # Deteksi grid & OCR digit
├── quick_test.py           # Test koneksi ADB
├── requirements.txt        # Python dependencies
├── README.md               # Dokumentasi ini
└── screenshot/             # Contoh screenshot game
    ├── photo_2026-06-02_14-29-09.jpg
    └── photo_2026-06-02_14-29-11.jpg
```

## Konfigurasi & Kalibrasi

Semua nilai yang mungkin perlu disesuaikan ada di **`config.py`** — tidak perlu
mengubah kode lain:

- **`TESSERACT_CMD`** — path ke `tesseract.exe`.
- **`GRID_BOUNDS_FRAC`** — posisi grid (fallback bila deteksi otomatis gagal).
- **`NUMBER_PAD_*_FRAC`** — posisi baris angka 1-9. **Sesuaikan ini** bila tap
  angka meleset; nilainya berupa fraksi 0..1 terhadap lebar/tinggi layar.
- **`MOVE_DELAY` / `TAP_DELAY`** — atur kecepatan pengisian.

Grid sudoku dideteksi otomatis dari screenshot (OpenCV), jadi koordinat cell
tidak perlu dikalibrasi manual selama grid terlihat jelas.

## Troubleshooting

### Device tidak terdeteksi

```bash
# Cek devices yang terhubung
adb devices

# Jika belum ada, kemungkinan:
# 1. Driver USB belum terinstall
# 2. USB Debugging belum diaktifkan
# 3. Izin belum diberikan di device
```

### Screenshot tidak bisa diambil

```bash
# Cek permission:
adb shell ls -l /sdcard/

# Jika permission denied, restart ADB:
adb kill-server
adb start-server
```

### OCR parsing tidak akurat

- Pastikan lighting smartphone cukup terang
- Posisikan phone tegak lurus dengan layar jelas
- Jika tetap gagal, gunakan input manual
- Tingkatkan threshold di `ocr_parser.py` jika diperlukan

### Tap tidak tepat

Jika tap tidak mengenai cell/number yang tepat:
- Sesuaikan `NUMBER_PAD_*_FRAC` dan `GRID_BOUNDS_FRAC` di `config.py`
- Periksa `current_sudoku.png` untuk melihat posisi grid yang ter-capture
- Jalankan `quick_test.py` untuk verifikasi koneksi & ukuran layar

## Algoritma

### Sudoku Solver
- Menggunakan **Backtracking Algorithm**
- Valid check untuk baris, kolom, dan 3x3 box
- Time complexity: O(9^(n*n)) worst case, biasanya lebih cepat

### OCR Parser
- Menggunakan **Tesseract OCR** untuk digit recognition
- Image preprocessing: threshold, resize
- Fallback ke manual input jika parsing gagal

### ADB Controller
- Tap simulation untuk interact dengan game
- Screenshot capture ke device storage
- Multi-device support

## Tips & Trik

1. **Jika game sudah partially filled:**
   - Program akan hanya mengisi cell kosong
   - Pastikan board yang ter-capture sudah up-to-date

2. **Untuk akurasi OCR lebih tinggi:**
   - Gunakan game dengan font yang jelas
   - Atur brightness smartphone ke maksimal
   - Close notifications yang menghalangi view

3. **Atur delay sesuai kebutuhan:**
   - Edit `delay_between` di `main.py`
   - Jika terlalu cepat: tingkatkan delay (0.8 → 1.0)
   - Jika terlalu lambat: kurangi delay (0.8 → 0.5)

4. **Debug dengan screenshot:**
   - `current_sudoku.png` - screenshot awal (input OCR)
   - `sudoku_solved.png` - screenshot hasil akhir setelah pengisian

## Kontribusi

Feel free untuk menambah fitur:
- Better OCR accuracy
- GUI interface
- Support untuk easy/hard difficulty
- Hint system integration
- Multiple game support

## Lisensi

MIT License - Feel free to use and modify

## Author

Created for AI Sudoku Solver Project
