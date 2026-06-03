"""
ADB Controller — mengontrol smartphone Android lewat ADB (Android Debug Bridge).

Tugasnya: deteksi device, ambil screenshot, dan simulasi tap pada grid sudoku
maupun number pad. Koordinat tap memakai ruang koordinat yang sama dengan
screenshot device, sehingga grid yang terdeteksi dari gambar bisa langsung
dipakai untuk menentukan posisi tap.
"""

import subprocess
import time

import cv2
import numpy as np

import config


class ADBError(Exception):
    """Dilempar saat perintah ADB gagal dengan cara yang tidak bisa dipulihkan."""


class ADBController:
    def __init__(self, device_id=None):
        self.adb_path = self._resolve_adb_path()
        # Set dulu (None) agar _run bisa dipakai oleh _detect_device.
        self.device_id = device_id
        if not self.device_id:
            self.device_id = self._detect_device()
        self._screen_size = None
        # Bounding box grid dalam piksel layar: (x, y, w, h).
        # Diisi oleh proses kalibrasi (lihat ocr_parser / main).
        self.grid_bounds = None
        # Fungsi deteksi grid dari sebuah image (mis. SudokuOCRParser.find_grid_bounds).
        # Diisi oleh main; dipakai untuk mendeteksi iklan saat pengisian.
        self.grid_detector = None
        # Fungsi pengenal digit dari cell grayscale (mis. SudokuOCRParser._recognize_digit).
        # Diisi oleh main; dipakai untuk memverifikasi cell benar-benar terisi.
        self.digit_reader = None

    # ------------------------------------------------------------------ #
    # Setup & perintah dasar
    # ------------------------------------------------------------------ #
    @staticmethod
    def _resolve_adb_path():
        """Cari executable adb dari daftar kandidat di config."""
        for path in config.ADB_CANDIDATE_PATHS:
            try:
                result = subprocess.run(
                    [path, "version"], capture_output=True, timeout=5
                )
                if result.returncode == 0:
                    return path
            except (OSError, subprocess.SubprocessError):
                continue
        return "adb"  # fallback; error sebenarnya akan muncul saat dipakai

    def _run(self, args, binary=False, timeout=config.ADB_TIMEOUT):
        """
        Jalankan perintah adb.

        args   : list argumen setelah 'adb' (mis. ["shell", "input", "tap", ...])
        binary : True bila output adalah data biner (mis. PNG screenshot)
        Return : (stdout, returncode). stdout berupa bytes bila binary=True.
        """
        cmd = [self.adb_path]
        if self.device_id:
            cmd += ["-s", self.device_id]
        cmd += [str(a) for a in args]

        try:
            result = subprocess.run(
                cmd, capture_output=True, timeout=timeout, text=not binary
            )
            out = result.stdout if binary else result.stdout.strip()
            return out, result.returncode
        except subprocess.TimeoutExpired:
            print(f"[ADB] Timeout: {' '.join(map(str, args))}")
            return (b"" if binary else ""), 1
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"[ADB] Error: {exc}")
            return (b"" if binary else ""), 1

    def _detect_device(self):
        """Ambil ID device pertama yang berstatus 'device' (online)."""
        out, _ = self._run(["devices"])
        for line in out.splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2 and parts[1] == "device":
                return parts[0]
        return None

    def is_connected(self):
        """True bila device terdeteksi dan online."""
        if not self.device_id:
            return False
        out, _ = self._run(["devices"])
        return any(
            line.startswith(self.device_id) and line.split()[-1] == "device"
            for line in out.splitlines()[1:]
        )

    @property
    def screen_size(self):
        """(width, height) layar device, di-cache setelah panggilan pertama."""
        if self._screen_size is None:
            out, _ = self._run(["shell", "wm", "size"])
            self._screen_size = (1080, 1920)  # default aman
            if "Physical size:" in out:
                try:
                    size = out.split("Physical size:")[-1].strip()
                    w, h = (int(v) for v in size.split("x"))
                    self._screen_size = (w, h)
                except ValueError:
                    pass
        return self._screen_size

    # ------------------------------------------------------------------ #
    # Screenshot
    # ------------------------------------------------------------------ #
    def take_screenshot(self, save_path):
        """
        Ambil screenshot dan simpan ke save_path.

        Memakai `exec-out screencap -p` agar PNG tidak rusak oleh translasi
        newline (masalah klasik `adb shell screencap`). Return save_path bila
        sukses, None bila gagal.
        """
        data, code = self._run(["exec-out", "screencap", "-p"], binary=True)
        if code == 0 and data[:8] == b"\x89PNG\r\n\x1a\n":
            with open(save_path, "wb") as f:
                f.write(data)
            return save_path

        # Fallback: screencap ke storage device lalu pull.
        self._run(["shell", "screencap", "-p", config.SCREENSHOT_DEVICE_PATH])
        time.sleep(0.3)
        _, code = self._run(["pull", config.SCREENSHOT_DEVICE_PATH, save_path])
        self._run(["shell", "rm", config.SCREENSHOT_DEVICE_PATH])
        return save_path if code == 0 else None

    # ------------------------------------------------------------------ #
    # Tap
    # ------------------------------------------------------------------ #
    def tap(self, x, y):
        """Tap pada koordinat piksel (x, y)."""
        _, code = self._run(["shell", "input", "tap", int(x), int(y)])
        time.sleep(config.TAP_DELAY)
        return code == 0

    def _cell_center(self, row, col):
        """Pusat cell (row, col) dalam piksel, dari grid_bounds atau fallback fraksi."""
        if self.grid_bounds:
            gx, gy, gw, gh = self.grid_bounds
        else:
            w, h = self.screen_size
            f = config.GRID_BOUNDS_FRAC
            gx, gy = f["left"] * w, f["top"] * h
            gw = (f["right"] - f["left"]) * w
            gh = (f["bottom"] - f["top"]) * h

        x = gx + (col + 0.5) * gw / 9
        y = gy + (row + 0.5) * gh / 9
        return x, y

    def tap_cell(self, row, col):
        """Tap pada cell grid (row, col), keduanya 0-indexed (0..8)."""
        x, y = self._cell_center(row, col)
        return self.tap(x, y)

    def tap_number(self, number):
        """Tap angka 1-9 pada number pad di bawah grid."""
        if not 1 <= number <= 9:
            return False
        w, h = self.screen_size
        x_first = config.NUMBER_PAD_X_FIRST_FRAC * w
        x_last = config.NUMBER_PAD_X_LAST_FRAC * w
        x = x_first + (number - 1) / 8 * (x_last - x_first)
        y = config.NUMBER_PAD_Y_FRAC * h
        return self.tap(x, y)

    # ------------------------------------------------------------------ #
    # Deteksi iklan (grid masih terlihat?)
    # ------------------------------------------------------------------ #
    def _capture_image(self):
        """Ambil screenshot ke memori sebagai array BGR (cv2). None bila gagal."""
        data, code = self._run(["exec-out", "screencap", "-p"], binary=True)
        if code != 0 or data[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)

    def _bounds_match(self, a, b):
        """True bila dua bounding box grid (x, y, w, h) kira-kira sama posisi & ukuran."""
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        tol = config.GRID_MATCH_TOL
        ref = max(bw, bh)
        # Pusat tidak boleh bergeser jauh, ukuran tidak boleh beda jauh.
        center_ok = (
            abs((ax + aw / 2) - (bx + bw / 2)) < tol * ref
            and abs((ay + ah / 2) - (by + bh / 2)) < tol * ref
        )
        size_ok = abs(aw - bw) < tol * ref and abs(ah - bh) < tol * ref
        return center_ok and size_ok

    def is_game_visible(self):
        """
        True bila grid sudoku masih terlihat di layar pada posisi terkalibrasi.
        Dipakai untuk mendeteksi iklan yang menutupi layar. Bila tidak bisa
        memverifikasi (detektor/bounds belum diset), anggap terlihat agar
        pengisian tidak macet.
        """
        if not self.grid_detector or not self.grid_bounds:
            return True

        img = self._capture_image()
        if img is None:
            return True  # gagal screenshot -> jangan blok pengisian

        bounds = self.grid_detector(img)
        return bounds is not None and self._bounds_match(bounds, self.grid_bounds)

    def read_cell(self, row, col, image=None):
        """
        Baca angka pada cell (row, col) dari layar saat ini.
        Return 0 bila kosong, atau None bila tidak bisa membaca.
        `image` (BGR) opsional supaya satu screenshot bisa dipakai ulang.
        """
        if not self.digit_reader or not self.grid_bounds:
            return None
        if image is None:
            image = self._capture_image()
        if image is None:
            return None

        gx, gy, gw, gh = self.grid_bounds
        cw, ch = gw / 9, gh / 9
        x1, y1 = int(gx + col * cw), int(gy + row * ch)
        x2, y2 = int(x1 + cw), int(y1 + ch)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return self.digit_reader(gray[y1:y2, x1:x2])

    def wait_until_visible(self):
        """
        Bila grid tidak terlihat (kemungkinan iklan), tunggu sampai muncul lagi.
        Return True bila grid akhirnya terlihat, False bila timeout.
        """
        if self.is_game_visible():
            return True

        print("  [!] Iklan terdeteksi — menunggu sampai iklan ditutup...")
        waited = 0.0
        while waited < config.AD_WAIT_TIMEOUT:
            time.sleep(config.AD_WAIT_POLL)
            waited += config.AD_WAIT_POLL
            if self.is_game_visible():
                print(f"  [+] Grid muncul kembali (setelah {waited:.0f}s), melanjutkan...")
                time.sleep(config.AD_RESUME_DELAY)
                return True

        print(f"  [x] Timeout {config.AD_WAIT_TIMEOUT}s menunggu iklan ditutup.")
        return False

    # ------------------------------------------------------------------ #
    # Orkestrasi pengisian
    # ------------------------------------------------------------------ #
    def fill_sudoku(self, moves, move_delay=config.MOVE_DELAY):
        """
        Isi sudoku berdasarkan daftar moves: list of (row, col, value).
        Setiap move = tap cell lalu tap angka.

        Bila AD_CHECK_ENABLED, sebelum tiap move dipastikan grid masih terlihat;
        bila iklan menutupi layar, pengisian dijeda sampai iklan ditutup.
        """
        if not self.is_connected():
            raise ADBError("Device tidak terhubung")

        check_ads = config.AD_CHECK_ENABLED and self.grid_detector and self.grid_bounds
        verify = config.FILL_VERIFY_ENABLED and self.digit_reader and self.grid_bounds

        total = len(moves)
        failed = []
        print(f"Mulai mengisi {total} cell...")
        for idx, (row, col, value) in enumerate(moves, start=1):
            print(f"  [{idx:>2}/{total}] cell ({row},{col}) = {value}")

            # Beberapa kali percobaan: tangani tap yang "dimakan" pop-up
            # achievement / iklan yang membuat cell gagal terisi.
            filled = False
            for attempt in range(1, config.FILL_MAX_RETRY + 1):
                if check_ads and not self.wait_until_visible():
                    raise ADBError(
                        "Iklan tidak ditutup dalam batas waktu; pengisian dihentikan"
                    )

                self.tap_cell(row, col)
                self.tap_number(value)
                time.sleep(move_delay)

                if not verify:
                    filled = True
                    break

                actual = self.read_cell(row, col)
                if actual == value:
                    filled = True
                    break

                # Gagal terisi -> kemungkinan pop-up menutupi. Tunggu sebentar
                # (beri waktu pop-up hilang), pastikan grid terlihat, lalu ulangi.
                print(
                    f"       cell terbaca '{actual if actual else 'kosong'}', "
                    f"mengulang (percobaan {attempt}/{config.FILL_MAX_RETRY})..."
                )
                time.sleep(config.FILL_RETRY_DELAY)

            if not filled:
                print(f"       [x] cell ({row},{col}) gagal diisi setelah "
                      f"{config.FILL_MAX_RETRY} percobaan")
                failed.append((row, col, value))

        if failed:
            print(f"Selesai dengan {len(failed)} cell gagal: {failed}")
        else:
            print("Selesai mengisi sudoku!")
        return not failed
