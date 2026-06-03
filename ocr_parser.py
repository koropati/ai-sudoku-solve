"""
OCR Parser — mengekstrak grid sudoku 9x9 dari screenshot.

Alur:
  1. Deteksi bounding box grid (kontur persegi terbesar).
  2. Bagi grid jadi 9x9 cell.
  3. Kenali digit tiap cell pakai Tesseract; cell kosong -> 0.

Bila deteksi grid gagal, tersedia fallback ke input manual.
"""

import os

import cv2
import numpy as np
import pytesseract

import config


class SudokuOCRParser:
    def __init__(self):
        # Set path Tesseract bila ada (penting di Windows).
        if os.path.exists(config.TESSERACT_CMD):
            pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_CMD

    @staticmethod
    def ocr_available():
        """True bila binary Tesseract bisa dipanggil."""
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------ #
    # Deteksi grid
    # ------------------------------------------------------------------ #
    @staticmethod
    def find_grid_bounds(image):
        """
        Temukan bounding box grid sudoku.
        Return (x, y, w, h) dalam piksel, atau None bila tidak ketemu.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, 5
        )

        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        img_area = gray.shape[0] * gray.shape[1]
        best, best_area = None, 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 0.15 * img_area:  # buang kontur kecil
                continue
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
            x, y, w, h = cv2.boundingRect(approx)
            aspect = w / float(h) if h else 0
            if 0.8 < aspect < 1.2 and area > best_area:  # kira-kira persegi
                best, best_area = (x, y, w, h), area

        return best

    # ------------------------------------------------------------------ #
    # Pengenalan digit
    # ------------------------------------------------------------------ #
    @staticmethod
    def _ocr_digit(prepared):
        """
        Jalankan Tesseract pada gambar digit yang sudah disiapkan (gelap di
        latar putih). Coba beberapa PSM; return 0 bila tak ada digit terbaca.
        """
        for psm in (10, 13, 7, 6):
            text = pytesseract.image_to_string(
                prepared,
                config=f"--psm {psm} -c tessedit_char_whitelist=123456789",
            )
            digits = "".join(filter(str.isdigit, text))
            if digits:
                return int(digits[0])
        return 0

    @staticmethod
    def _recognize_digit(cell_gray):
        """Kenali satu digit (1-9) dari cell grayscale. Return 0 bila kosong."""
        h, w = cell_gray.shape
        margin = int(min(h, w) * config.CELL_MARGIN_FRAC)
        inner = cell_gray[margin:h - margin, margin:w - margin]
        if inner.size == 0:
            return 0

        # Digit gelap di atas background terang (termasuk cell highlight biru)
        # -> INV + Otsu supaya digit jadi putih, background jadi hitam.
        _, binv = cv2.threshold(
            inner, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )

        # Buang bintik kecil supaya tidak salah dianggap digit / mengganggu
        # pencarian kontur.
        binv = cv2.morphologyEx(
            binv, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)
        )

        # Cari blob digit terbesar. Lebih andal daripada sekadar menghitung
        # rasio piksel gelap: cell kosong tidak punya blob besar/tinggi.
        contours, _ = cv2.findContours(
            binv, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        if not contours:
            return 0

        ih, iw = inner.shape
        digit_c = max(contours, key=cv2.contourArea)
        dx, dy, dw, dh = cv2.boundingRect(digit_c)

        # Sebuah digit harus cukup tinggi dan punya massa piksel yang memadai.
        # Filter ini menyaring garis grid sisa & noise pada cell kosong.
        if dh < ih * config.MIN_DIGIT_HEIGHT_FRAC:
            return 0
        if cv2.contourArea(digit_c) < inner.size * config.MIN_DARK_PIXEL_RATIO:
            return 0

        # Crop ketat ke bounding box digit, lalu tempel ke kanvas persegi
        # (mempertahankan rasio aspek) supaya Tesseract melihat digit yang
        # terpusat — ini penting agar 1/7/9 dst tidak salah dibaca.
        digit = binv[dy:dy + dh, dx:dx + dw]
        side = max(dw, dh)
        canvas = np.zeros((side, side), np.uint8)
        oy, ox = (side - dh) // 2, (side - dw) // 2
        canvas[oy:oy + dh, ox:ox + dw] = digit

        prepared = cv2.bitwise_not(canvas)  # digit hitam, latar putih
        prepared = cv2.resize(prepared, (64, 64), interpolation=cv2.INTER_AREA)
        prepared = cv2.copyMakeBorder(
            prepared, 16, 16, 16, 16, cv2.BORDER_CONSTANT, value=255
        )

        return SudokuOCRParser._ocr_digit(prepared)

    # ------------------------------------------------------------------ #
    # Parsing penuh
    # ------------------------------------------------------------------ #
    def parse_screenshot(self, image_path):
        """
        Parse board dari screenshot.
        Return (board, grid_bounds) di mana board = list 9x9 (0 = kosong),
        atau (None, None) bila grid tidak terdeteksi.
        """
        if not self.ocr_available():
            print("Error: Tesseract OCR tidak ditemukan.")
            print(f"  Install dari https://github.com/UB-Mannheim/tesseract/wiki")
            print(f"  lalu pastikan path benar di config.TESSERACT_CMD")
            print(f"  (sekarang: {config.TESSERACT_CMD})")
            return None, None

        image = cv2.imread(image_path)
        if image is None:
            print(f"Error: tidak bisa membaca image {image_path}")
            return None, None

        bounds = self.find_grid_bounds(image)
        if bounds is None:
            print("Error: grid sudoku tidak terdeteksi")
            return None, None

        x, y, w, h = bounds
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        cell_w, cell_h = w / 9, h / 9

        board = []
        for row in range(9):
            board_row = []
            for col in range(9):
                x1, y1 = int(x + col * cell_w), int(y + row * cell_h)
                x2, y2 = int(x1 + cell_w), int(y1 + cell_h)
                board_row.append(self._recognize_digit(gray[y1:y2, x1:x2]))
            board.append(board_row)

        return board, bounds

    @staticmethod
    def parse_manual_input():
        """Input board manual baris per baris (9 angka, 0 = kosong)."""
        print("Masukkan 9 baris, masing-masing 9 angka dipisah spasi (0 = kosong):")
        board = []
        for i in range(9):
            while True:
                values = input(f"  Baris {i + 1}: ").split()
                if len(values) != 9:
                    print("    Harus tepat 9 angka.")
                    continue
                try:
                    row = [int(v) for v in values]
                except ValueError:
                    print("    Input harus berupa angka.")
                    continue
                if all(0 <= v <= 9 for v in row):
                    board.append(row)
                    break
                print("    Gunakan angka 0-9.")
        return board
