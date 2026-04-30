import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_FILE = "data_0.csv"   # change file name here
AXIS = "z"                 # x, y, or z

G_TO_MS2 = 9.80665

data_path = os.path.join(BASE_DIR, "data", DATA_FILE)
plots_dir = os.path.join(BASE_DIR, "plots")
os.makedirs(plots_dir, exist_ok=True)

df = pd.read_csv(data_path, encoding="utf-8-sig")
df.columns = df.columns.str.strip()

print("Detected WitMotion Windows export format")

axis_map = {
    "x": "Acceleration X(g)",
    "y": "Acceleration Y(g)",
    "z": "Acceleration Z(g)",
}

acc_g = df[axis_map[AXIS]].astype(float).to_numpy()

# Parse Windows time column
time_raw = df["Time"].astype(str).str.strip()

try:
    t = pd.to_datetime(time_raw, format="%H:%M:%S.%f")
    time_s = (t - t.iloc[0]).dt.total_seconds().to_numpy()
except Exception:
    print("Could not parse Time column. Using assumed 10 Hz timing.")
    assumed_fs = 10
    time_s = np.arange(len(acc_g)) / assumed_fs

# Clean data
valid = ~np.isnan(time_s) & ~np.isnan(acc_g)
time_s = time_s[valid]
acc_g = acc_g[valid]

# Dynamic acceleration: remove gravity / DC offset
acc_dynamic_g = acc_g - np.mean(acc_g)
acc_dynamic_ms2 = acc_dynamic_g * G_TO_MS2

# Metrics
rms_g = np.sqrt(np.mean(acc_dynamic_g ** 2))
rms_ms2 = rms_g * G_TO_MS2

peak_g = np.max(np.abs(acc_dynamic_g))
peak_ms2 = peak_g * G_TO_MS2

peak_to_peak_g = np.max(acc_dynamic_g) - np.min(acc_dynamic_g)
peak_to_peak_ms2 = peak_to_peak_g * G_TO_MS2

dt = np.mean(np.diff(time_s))
fs = 1 / dt

# FFT
n = len(acc_dynamic_g)

dominant_freq = None

if n > 3 and fs > 2:
    window = np.hanning(n)
    fft_values = np.fft.rfft(acc_dynamic_g * window)
    fft_freqs = np.fft.rfftfreq(n, d=dt)
    fft_magnitude = np.abs(fft_values) / n

    valid_freq = fft_freqs > 1.0

    if np.any(valid_freq):
        dominant_freq = fft_freqs[valid_freq][np.argmax(fft_magnitude[valid_freq])]
else:
    fft_freqs = np.array([])
    fft_magnitude = np.array([])

# Print summary
print("\n=== VIBRATION ANALYSIS SUMMARY ===")
print(f"Data file: {DATA_FILE}")
print(f"Selected axis: {AXIS}")
print(f"Samples: {n}")
print(f"Estimated sampling rate: {fs:.2f} Hz")
print("")
print(f"RMS acceleration: {rms_g:.5f} g | {rms_ms2:.5f} m/s²")
print(f"Peak acceleration: {peak_g:.5f} g | {peak_ms2:.5f} m/s²")
print(f"Peak-to-peak acceleration: {peak_to_peak_g:.5f} g | {peak_to_peak_ms2:.5f} m/s²")

if dominant_freq is not None:
    print(f"Dominant frequency: {dominant_freq:.2f} Hz")
else:
    print("Dominant frequency: not available")

# Plots
base_name = os.path.splitext(DATA_FILE)[0]

time_plot_path = os.path.join(plots_dir, f"{base_name}_{AXIS}_time.png")
fft_plot_path = os.path.join(plots_dir, f"{base_name}_{AXIS}_fft.png")

plt.figure(figsize=(12, 6))
plt.plot(time_s, acc_dynamic_g)
plt.title(f"Dynamic Acceleration vs Time ({AXIS}-axis)")
plt.xlabel("Time (s)")
plt.ylabel("Dynamic Acceleration (g)")
plt.grid(True)
plt.tight_layout()
plt.savefig(time_plot_path, dpi=300)
plt.show()

if len(fft_freqs) > 0:
    plt.figure(figsize=(12, 6))
    plt.plot(fft_freqs, fft_magnitude)
    plt.title(f"FFT Spectrum ({AXIS}-axis)")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude (g)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(fft_plot_path, dpi=300)
    plt.show()

print(f"\nTime plot saved to: {time_plot_path}")
print(f"FFT plot saved to: {fft_plot_path}")