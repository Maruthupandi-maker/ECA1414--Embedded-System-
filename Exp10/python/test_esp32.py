import argparse
import re
import sys
import time

import serial


def read_response(ser, timeout=2.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        line = ser.readline().decode("utf-8", errors="replace").strip()
        if line:
            return line
    raise TimeoutError("No response received from ESP32")


def send_command(ser, command):
    ser.reset_input_buffer()
    ser.write((command + "\n").encode("utf-8"))
    ser.flush()
    return read_response(ser)


def main():
    parser = argparse.ArgumentParser(description="Automated ESP32 serial tests")
    parser.add_argument("--port", required=True, help="Serial port, e.g. COM5")
    parser.add_argument("--baud", type=int, default=115200)
    args = parser.parse_args()

    passed = 0
    total = 4

    try:
        with serial.Serial(args.port, args.baud, timeout=0.2) as ser:
            # Opening the serial port can reset some ESP32 boards.
            time.sleep(2.0)
            ser.reset_input_buffer()

            tests = [
                ("PING response", "PING", lambda x: x == "PONG"),
                ("LED ON command", "LED ON", lambda x: x == "LED:ON"),
                ("LED OFF command", "LED OFF", lambda x: x == "LED:OFF"),
                ("ADC response format", "READ ADC",
                 lambda x: re.fullmatch(r"ADC:\d{1,4}", x) is not None),
            ]

            for name, command, check in tests:
                try:
                    response = send_command(ser, command)
                    if check(response):
                        print(f"[PASS] {name} ({response})")
                        passed += 1
                    else:
                        print(f"[FAIL] {name} (received: {response})")
                except Exception as exc:
                    print(f"[FAIL] {name} ({exc})")

    except serial.SerialException as exc:
        print(f"Serial error: {exc}")
        print("Check the COM port, USB cable, and whether another app is using the port.")
        sys.exit(2)

    print(f"{passed}/{total} tests passed")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
