"""
log_serial.py

Reads CSV-formatted lines from the STM32 over serial (UART via the ST-Link's
virtual COM port) and saves them to a timestamped CSV file for later plotting.

Expected firmware output format, one line per sample:
    timestamp_ms,voltage_V,current_A,power_W,duty

Add this line to your main loop in main.c to produce that format:
    printf("%lu,%.3f,%.3f,%.3f,%.3f\r\n", HAL_GetTick(), voltage, current, power, duty);

Install dependencies once:
    pip install pyserial

Usage:
    python log_serial.py --port COM5 --duration 60
    python log_serial.py --port /dev/ttyACM0 --out data/run1.csv
    python log_serial.py --port COM5          # logs until you press Ctrl+C
"""

import argparse
import csv
import datetime
import os
import sys
import time

import serial


def main():
    parser = argparse.ArgumentParser(description="Log MPPT data from an STM32 over serial.")
    parser.add_argument("--port", required=True,
                         help="Serial port, e.g. COM5 (Windows) or /dev/ttyACM0 (Linux) or /dev/tty.usbmodemXXXX (Mac)")
    parser.add_argument("--baud", type=int, default=115200,
                         help="Baud rate — must match your firmware's USART2 setting (default 115200)")
    parser.add_argument("--duration", type=float, default=None,
                         help="How many seconds to log for. Omit to log until Ctrl+C.")
    parser.add_argument("--out", default=None,
                         help="Output CSV path. Defaults to data/run_<timestamp>.csv")
    args = parser.parse_args()

    if args.out is None:
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        args.out = f"data/run_{stamp}.csv"

    print(f"Opening {args.port} at {args.baud} baud...")
    try:
        ser = serial.Serial(args.port, args.baud, timeout=1)
    except serial.SerialException as e:
        print(f"Could not open serial port: {e}")
        print("Check that the port name is correct and that no other program "
              "(CubeIDE's terminal, PuTTY, etc.) currently has it open.")
        sys.exit(1)

    # Opening the port can trigger a reset on some boards; give it a moment
    # and clear out any partial/garbage bytes left over from that reset.
    time.sleep(2)
    ser.reset_input_buffer()

    out_dir = os.path.dirname(args.out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    print(f"Logging to {args.out}")
    print("Press Ctrl+C to stop." if args.duration is None else f"Logging for {args.duration} seconds.")

    start_time = time.time()
    row_count = 0

    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_ms", "voltage_V", "current_A", "power_W", "duty"])

        try:
            while True:
                if args.duration is not None and (time.time() - start_time) > args.duration:
                    break

                line = ser.readline().decode(errors="ignore").strip()
                if not line:
                    continue

                fields = line.split(",")
                if len(fields) != 5:
                    # Not a data line (could be stray text, a partial line, etc.) — skip it.
                    continue

                try:
                    fields = [float(x) for x in fields]
                except ValueError:
                    continue

                writer.writerow(fields)
                f.flush()
                row_count += 1
                if row_count % 10 == 0:
                    print(f"  {row_count} rows logged...")

        except KeyboardInterrupt:
            print("\nStopped by user.")

    ser.close()
    print(f"Done. {row_count} rows written to {args.out}")


if __name__ == "__main__":
    main()
