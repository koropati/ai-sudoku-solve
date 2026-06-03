"""
Sudoku Solver — penyelesaian sudoku dengan algoritma backtracking.

Board direpresentasikan sebagai list 9x9 berisi int, dengan 0 untuk cell kosong.
"""


class SudokuSolver:
    def __init__(self, board):
        # Salin board agar input asli tidak ikut termodifikasi saat solving.
        self.board = [row[:] for row in board]

    def is_valid(self, row, col, num):
        """Cek apakah `num` boleh ditempatkan di (row, col)."""
        # Baris & kolom
        for i in range(9):
            if self.board[row][i] == num or self.board[i][col] == num:
                return False
        # Box 3x3
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if self.board[i][j] == num:
                    return False
        return True

    def is_valid_board(self):
        """Validasi board awal: tidak ada angka yang melanggar aturan sudoku."""
        for row in range(9):
            for col in range(9):
                num = self.board[row][col]
                if num == 0:
                    continue
                self.board[row][col] = 0  # kosongkan sementara agar tak self-bentrok
                ok = self.is_valid(row, col, num)
                self.board[row][col] = num
                if not ok:
                    return False
        return True

    def _find_empty(self):
        """Kembalikan (row, col) cell kosong pertama, atau None bila penuh."""
        for row in range(9):
            for col in range(9):
                if self.board[row][col] == 0:
                    return row, col
        return None

    def solve(self):
        """Selesaikan board secara in-place. Return True bila ada solusi."""
        empty = self._find_empty()
        if empty is None:
            return True  # tidak ada cell kosong -> selesai

        row, col = empty
        for num in range(1, 10):
            if self.is_valid(row, col, num):
                self.board[row][col] = num
                if self.solve():
                    return True
                self.board[row][col] = 0
        return False

    def get_solution(self):
        """Return board terselesaikan, atau None bila tidak solvable."""
        if not self.is_valid_board():
            return None
        return self.board if self.solve() else None

    def get_next_moves(self, original_board):
        """
        Hitung langkah pengisian dari board awal ke solusi.
        Return list of (row, col, value) hanya untuk cell yang awalnya kosong.
        """
        if self.get_solution() is None:
            return []

        return [
            (row, col, self.board[row][col])
            for row in range(9)
            for col in range(9)
            if original_board[row][col] == 0
        ]
