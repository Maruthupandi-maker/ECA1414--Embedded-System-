import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Flash standard ESP32 Arduino binaries")
    parser.add_argument("--port", required=True, help="Serial port, e.g. COM5")
    parser.add_argument("--build-dir", default="firmware/build",
                        help="Directory containing bootloader.bin, partitions.bin, boot_app0.bin, firmware.bin")
    parser.add_argument("--baud", type=int, default=460800)
    args = parser.parse_args()

    build_dir = Path(args.build_dir)
    required = [
        ("0x1000", "bootloader.bin"),
        ("0x8000", "partitions.bin"),
        ("0xE000", "boot_app0.bin"),
        ("0x10000", "firmware.bin"),
    ]

    missing = [name for _, name in required if not (build_dir / name).is_file()]
    if missing:
        print("Missing binary file(s): " + ", ".join(missing))
        print(f"Place the compiled files in: {build_dir.resolve()}")
        sys.exit(1)

    esptool = shutil.which("esptool")
    if esptool is None:
        # Supports environments where the package exposes the module entry point.
        command = [sys.executable, "-m", "esptool"]
    else:
        command = [esptool]

    command += [
        "--chip", "esp32",
        "--port", args.port,
        "--baud", str(args.baud),
        "write_flash",
        "-z",
    ]

    for offset, filename in required:
        command += [offset, str(build_dir / filename)]

    print("Starting ESP32 firmware flashing...")
    print("Command:", " ".join(command))
    result = subprocess.run(command, check=False)
    if result.returncode == 0:
        print("Firmware flashing completed successfully.")
    else:
        print("Firmware flashing failed. Check the port, board connection, binaries, and BOOT button.")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
