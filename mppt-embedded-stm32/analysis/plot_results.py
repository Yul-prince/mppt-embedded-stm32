"""
plot_results.py

Reads a CSV logged by log_serial.py and produces the standard set of MPPT
result plots, saved directly as PNG files ready to drop into a GitHub README
(no screenshotting needed).

Expected CSV columns:
    timestamp_ms, voltage_V, current_A, power_W, duty

Install dependencies once:
    pip install matplotlib pandas

Usage:
    python plot_results.py --csv data/run1.csv --out results/
    python plot_results.py --csv data/run1.csv --out results/ --pmp 10.1
    python plot_results.py --csv data/run2.csv --out results/ --pmp 8.5 --event-time 25
        (--event-time marks a vertical line at the given second, e.g. when you
         changed the light for a disturbance/re-convergence test)
"""

import argparse
import os

import matplotlib.pyplot as plt
import pandas as pd


def load_data(csv_path):
    df = pd.read_csv(csv_path)
    df["time_s"] = (df["timestamp_ms"] - df["timestamp_ms"].iloc[0]) / 1000.0
    return df


def plot_power_and_duty(df, out_dir, pmp=None, event_time=None):
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)

    axes[0].plot(df["time_s"], df["power_W"], label="Measured Power")
    if pmp is not None:
        axes[0].axhline(pmp, color="red", linestyle="--", label=f"Theoretical Pmp ({pmp:.2f} W)")
    if event_time is not None:
        axes[0].axvline(event_time, color="gray", linestyle=":", label="Disturbance")
    axes[0].set_ylabel("Power (W)")
    axes[0].set_title("MPPT Power Tracking Over Time")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(df["time_s"], df["duty"], color="orange")
    if event_time is not None:
        axes[1].axvline(event_time, color="gray", linestyle=":")
    axes[1].set_ylabel("Duty Cycle")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_title("Duty Cycle Over Time")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    path = os.path.join(out_dir, "convergence_plot.png")
    fig.savefig(path, dpi=150)
    print(f"Saved {path}")
    plt.close(fig)


def plot_voltage_current(df, out_dir):
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), sharex=True)

    axes[0].plot(df["time_s"], df["voltage_V"], color="green")
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Panel Voltage Over Time")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(df["time_s"], df["current_A"], color="purple")
    axes[1].set_ylabel("Current (A)")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_title("Panel Current Over Time")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    path = os.path.join(out_dir, "voltage_current_plot.png")
    fig.savefig(path, dpi=150)
    print(f"Saved {path}")
    plt.close(fig)


def plot_pv_trace(df, out_dir):
    fig, ax = plt.subplots(figsize=(7, 6))
    sc = ax.scatter(df["voltage_V"], df["power_W"], c=df["time_s"], cmap="viridis", s=15)
    ax.plot(df["voltage_V"], df["power_W"], color="gray", alpha=0.3, linewidth=0.8)
    cbar = fig.colorbar(sc, ax=ax)
    cbar.set_label("Time (s)")
    ax.set_xlabel("Voltage (V)")
    ax.set_ylabel("Power (W)")
    ax.set_title("P-V Trace: MPPT Hill-Climbing Path")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    path = os.path.join(out_dir, "pv_curve_trace.png")
    fig.savefig(path, dpi=150)
    print(f"Saved {path}")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Generate MPPT result plots from logged CSV data.")
    parser.add_argument("--csv", required=True, help="Path to the CSV file produced by log_serial.py")
    parser.add_argument("--out", default="results", help="Directory to save plots into (default: results/)")
    parser.add_argument("--pmp", type=float, default=None,
                         help="Theoretical max power in watts to draw as a reference line, e.g. Vmp*Imp")
    parser.add_argument("--event-time", type=float, default=None,
                         help="Time in seconds to mark a disturbance (e.g. light change) with a vertical line")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    df = load_data(args.csv)

    plot_power_and_duty(df, args.out, pmp=args.pmp, event_time=args.event_time)
    plot_voltage_current(df, args.out)
    plot_pv_trace(df, args.out)

    print("\nAll plots generated. Quick summary:")
    print(f"  Max power reached            : {df['power_W'].max():.3f} W")
    print(f"  Mean power (last 25% of run) : {df['power_W'].tail(max(len(df)//4, 1)).mean():.3f} W")
    print(f"  Final duty cycle             : {df['duty'].iloc[-1]:.3f}")


if __name__ == "__main__":
    main()
