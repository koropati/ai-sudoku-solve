#!/usr/bin/env python3
"""
AI Sudoku Solver — menyelesaikan game sudoku di smartphone Android via ADB.

Alur: konek device -> screenshot -> parse board (OCR/manual) -> solve ->
isi jawaban otomatis -> screenshot hasil.
"""

import sys
import time

from adb_controller import ADBController, ADBError
from ocr_parser import SudokuOCRParser
from sudoku_solver import SudokuSolver

SCREENSHOT_CURRENT = "current_sudoku.png"
SCREENSHOT_SOLVED = "sudoku_solved.png"


def display_board(board):
    """Cetak board sudoku dengan pemisah box."""
    print()
    for i, row in enumerate(board):
        if i % 3 == 0 and i != 0:
            print("------+-------+------")
        cells = [
            ("|" if j % 3 == 0 and j != 0 else "") + (str(n) if n else ".")
            for j, n in enumerate(row)
        ]
        print(" ".join(cells))
    print()


def connect_device():
    """Buat ADBController dan pastikan device online; keluar bila gagal."""
    print("[1] Menghubungkan ke device via ADB...")
    adb = ADBController()
    if not adb.device_id or not adb.is_connected():
        print("Error: tidak ada device Android yang terhubung.")
        print("  1. Sambungkan smartphone via kabel USB")
        print("  2. Aktifkan 'USB Debugging' di Developer options")
        print("  3. Cek dengan: adb devices")
        sys.exit(1)
    print(f"    Device terhubung: {adb.device_id} ({adb.screen_size[0]}x{adb.screen_size[1]})")
    return adb


def capture_board(adb):
    """Screenshot lalu parse board. Fallback ke input manual bila perlu."""
    print("\n[2] Mengambil screenshot...")
    path = adb.take_screenshot(SCREENSHOT_CURRENT)
    parser = SudokuOCRParser()

    if path:
        print(f"    Tersimpan: {path}")
        print("\n[3] Membaca board dari screenshot (OCR)...")
        board, bounds = parser.parse_screenshot(path)
        if board is not None:
            adb.grid_bounds = bounds  # kalibrasi tap dari grid yang terdeteksi
            adb.grid_detector = parser.find_grid_bounds  # untuk deteksi iklan saat mengisi
            adb.digit_reader = parser._recognize_digit   # untuk verifikasi cell terisi
            print("    Board terbaca. Periksa hasil OCR di bawah:")
            display_board(board)
            if input("Apakah board sudah benar? (y/n): ").strip().lower() == "y":
                return board
            print("    Beralih ke input manual...")
    else:
        print("    Screenshot gagal, beralih ke input manual...")

    board = parser.parse_manual_input()
    display_board(board)
    return board


def main():
    print("=" * 42)
    print("            AI SUDOKU SOLVER")
    print("=" * 42)

    adb = connect_device()
    board = capture_board(adb)
    original_board = [row[:] for row in board]

    print("[4] Menyelesaikan sudoku...")
    solver = SudokuSolver(board)
    moves = solver.get_next_moves(original_board)

    if not moves:
        print("    Tidak ada solusi: board mungkin invalid atau sudah penuh.")
        return

    print(f"    Solusi ditemukan, {len(moves)} cell perlu diisi:")
    display_board(solver.board)

    print("[5] Persiapan pengisian. Pastikan game sudoku terbuka di layar.")
    if input("Mulai mengisi otomatis? (y/n): ").strip().lower() != "y":
        print("Dibatalkan oleh user.")
        return

    print("\n[6] Mengisi sudoku...")
    try:
        adb.fill_sudoku(moves)
    except ADBError as exc:
        print(f"Error saat mengisi: {exc}")
        return

    time.sleep(1.5)
    print("\n[7] Mengambil screenshot hasil...")
    if adb.take_screenshot(SCREENSHOT_SOLVED):
        print(f"    Tersimpan: {SCREENSHOT_SOLVED}")

    print("\nSelesai!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDihentikan oleh user.")
        sys.exit(0)
