"""
Konfigurasi terpusat untuk AI Sudoku Solver.

Semua nilai yang mungkin perlu di-tweak (path, koordinat, timing) dikumpulkan
di sini supaya gampang dikalibrasi tanpa mengubah logika program.
"""

import os

# --------------------------------------------------------------------------- #
# ADB (Android Debug Bridge)
# --------------------------------------------------------------------------- #
_USER = os.getenv("USERNAME") or os.getenv("USER") or ""

# Lokasi adb yang dicoba secara berurutan. "adb" pertama = ambil dari PATH.
ADB_CANDIDATE_PATHS = [
    "adb",
    r"C:\Android\platform-tools\adb.exe",
    rf"C:\Users\{_USER}\AppData\Local\Android\Sdk\platform-tools\adb.exe",
]

ADB_TIMEOUT = 15  # detik, timeout untuk tiap perintah adb
SCREENSHOT_DEVICE_PATH = "/sdcard/sudoku_screen.png"

# --------------------------------------------------------------------------- #
# Tesseract OCR (sesuaikan jika install di lokasi lain)
# --------------------------------------------------------------------------- #
TESSERACT_CMD = r"C:\Users\Dewok\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

# --------------------------------------------------------------------------- #
# Kalibrasi layar (fraksi 0..1 terhadap lebar/tinggi screenshot)
#
# Screenshot device dan koordinat `input tap` berada di ruang koordinat yang
# sama, jadi fraksi ini bisa langsung dipakai untuk men-tap. Nilai default
# diturunkan dari contoh screenshot 576x1280 (rasio 9:20).
# --------------------------------------------------------------------------- #

# Bounding box grid sudoku — dipakai sebagai fallback bila deteksi otomatis
# (lewat OpenCV) gagal.
GRID_BOUNDS_FRAC = {
    "left": 0.014,
    "right": 0.986,
    "top": 0.182,
    "bottom": 0.620,
}

# Baris angka 1-9 di bawah grid. x_first = pusat "1", x_last = pusat "9".
NUMBER_PAD_Y_FRAC = 0.826
NUMBER_PAD_X_FIRST_FRAC = 0.083
NUMBER_PAD_X_LAST_FRAC = 0.917

# --------------------------------------------------------------------------- #
# Timing
# --------------------------------------------------------------------------- #
TAP_DELAY = 0.3   # jeda setelah tiap tap (detik)
MOVE_DELAY = 0.7  # jeda antar pengisian cell (detik)

# --------------------------------------------------------------------------- #
# Parameter OCR
# --------------------------------------------------------------------------- #
CELL_MARGIN_FRAC = 0.12       # bagian tepi cell yang dibuang (hindari garis grid)
MIN_DARK_PIXEL_RATIO = 0.02   # luas blob digit minimal (fraksi cell) -> di bawah ini kosong
MIN_DIGIT_HEIGHT_FRAC = 0.30  # tinggi blob digit minimal (fraksi tinggi cell) -> di bawah ini kosong

# --------------------------------------------------------------------------- #
# Deteksi iklan saat pengisian
#
# Sebelum tiap pengisian cell, program memverifikasi grid sudoku masih terlihat
# di layar. Bila iklan menutupi layar, grid tak terdeteksi -> pengisian dijeda
# sampai iklan ditutup (grid muncul kembali), baru dilanjutkan.
# --------------------------------------------------------------------------- #
AD_CHECK_ENABLED = True     # set False untuk mematikan deteksi iklan
AD_WAIT_POLL = 2.0          # detik antar pengecekan selagi menunggu iklan ditutup
AD_WAIT_TIMEOUT = 180       # detik maksimal menunggu iklan ditutup sebelum menyerah
AD_RESUME_DELAY = 1.0       # jeda setelah grid muncul lagi sebelum lanjut mengisi
GRID_MATCH_TOL = 0.20       # toleransi (fraksi) kecocokan posisi/ukuran grid saat verifikasi

# --------------------------------------------------------------------------- #
# Verifikasi pengisian per cell
#
# Setelah tiap cell diisi, board dibaca ulang untuk memastikan angka benar-benar
# masuk. Bila gagal (mis. tap "dimakan" pop-up achievement), tap diulang setelah
# jeda singkat sampai berhasil atau batas percobaan tercapai.
# --------------------------------------------------------------------------- #
FILL_VERIFY_ENABLED = True  # set False untuk mematikan verifikasi per cell
FILL_MAX_RETRY = 3          # jumlah percobaan ulang bila cell gagal terisi
FILL_RETRY_DELAY = 1.5      # jeda sebelum mengulang tap (beri waktu pop-up hilang)
