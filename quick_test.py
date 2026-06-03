"""
Quick Test — verifikasi koneksi ADB dan kemampuan screenshot.
Jalankan: python quick_test.py
"""

from adb_controller import ADBController


def main():
    print("Mengetes koneksi ADB...")
    adb = ADBController()

    if not adb.device_id:
        print("Tidak ada device terdeteksi.")
        print("  Pastikan: kabel USB tersambung, USB Debugging aktif, lalu 'adb devices'.")
        return

    print(f"  Device: {adb.device_id}")
    if not adb.is_connected():
        print("  Device terdeteksi tapi tidak online.")
        return

    print(f"  Terhubung. Ukuran layar: {adb.screen_size[0]}x{adb.screen_size[1]}")

    print("  Mengambil screenshot uji...")
    if adb.take_screenshot("test_screenshot.png"):
        print("  Screenshot tersimpan: test_screenshot.png")
    else:
        print("  Gagal mengambil screenshot.")


if __name__ == "__main__":
    main()
