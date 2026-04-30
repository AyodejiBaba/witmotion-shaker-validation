import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# PROJECT PATHS
# =========================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_FILE = "50Hz_60s_2.csv"

TIME_PLOT_FILE = "50Hz_acceleration_time.png"
FFT_PLOT_FILE = "50Hz_fft.png"

data_path = os.path.join(BASE_DIR, "data", DATA_FILE)
plots_dir = os.path.join(BASE_DIR, "plots")

time_plot_path = os.path.join(plots_dir, TIME_PLOT_FILE)
fft_plot_path = os.path.join(plots_dir, FFT_PLOT_FILE)

os.makedirs(plots_dir, exist_ok=True)

# =========================
# SETTINGS
# =========================

AXIS = "az_g"  # change to ax_g, ay_g, or az_g depending on strongest vibration axis
G_TO_MS2 = 9.80665

# =========================
# LOAD DATA
# =========================

df = pd.read_csv(data_path)

time_s = df["time_s"].to_numpy()
acc_g = df[AXIS].to_numpy()

# Remove NaN values if any
valid = ~np.isnan(time_s) & ~np.isnan(acc_g)
time_s = time_s[valid]
acc_g = acc_g[valid]

# =========================
# REMOVE DC / GRAVITY OFFSET
# =========================

acc_g_dynamic = acc_g - np.mean(acc_g)
acc_ms2_dynamic = acc_g_dynamic * G_TO_MS2

# =========================
# BASIC METRICS
# =========================

rms_g = np.sqrt(np.mean(acc_g_dynamic ** 2))
rms_ms2 = rms_g * G_TO_MS2

peak_g = np.max(np.abs(acc_g_dynamic))
peak_ms2 = peak_g * G_TO_MS2

peak_to_peak_g = np.max(acc_g_dynamic) - np.min(acc_g_dynamic)
peak_to_peak_ms2 = peak_to_peak_g * G_TO_MS2

# Estimate sampling frequency from time column
dt = np.mean(np.diff(time_s))
fs = 1 / dt

# =========================
# FFT
# =========================

n = len(acc_g_dynamic)

window = np.hanning(n)
acc_windowed = acc_g_dynamic * window

fft_values = np.fft.rfft(acc_windowed)
fft_freqs = np.fft.rfftfreq(n, d=dt)

fft_magnitude = np.abs(fft_values) / n

# Ignore DC / very low frequency when finding dominant peak
min_freq = 1.0
valid_freq = fft_freqs > min_freq

dominant_freq = fft_freqs[valid_freq][np.argmax(fft_magnitude[valid_freq])]
dominant_mag = np.max(fft_magnitude[valid_freq])

# =========================
# PRINT SUMMARY
# =========================

print("\n=== VIBRATION ANALYSIS SUMMARY ===")
print(f"Data file: {DATA_FILE}")
print(f"Selected axis: {AXIS}")
print(f"Samples: {n}")
print(f"Estimated sampling rate: {fs:.2f} Hz")
print("")
print(f"RMS acceleration: {rms_g:.5f} g | {rms_ms2:.5f} m/s²")
print(f"Peak acceleration: {peak_g:.5f} g | {peak_ms2:.5f} m/s²")
print(f"Peak-to-peak acceleration: {peak_to_peak_g:.5f} g | {peak_to_peak_ms2:.5f} m/s²")
print("")
print(f"Dominant frequency: {dominant_freq:.2f} Hz")
print(f"FFT magnitude at dominant frequency: {dominant_mag:.6f} g")

# =========================
# TIME DOMAIN PLOT
# =========================

plt.figure(figsize=(12, 6))
plt.plot(time_s, acc_g_dynamic)

plt.title(f"Dynamic Acceleration vs Time ({AXIS})")
plt.xlabel("Time (s)")
plt.ylabel("Dynamic Acceleration (g)")
plt.grid(True)

plt.tight_layout()
plt.savefig(time_plot_path, dpi=300)
plt.show()

# =========================
# FFT PLOT
# =========================

plt.figure(figsize=(12, 6))
plt.plot(fft_freqs, fft_magnitude)

plt.title(f"FFT Spectrum ({AXIS})")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (g)")
plt.xlim(0, fs / 2)
plt.grid(True)

plt.tight_layout()
plt.savefig(fft_plot_path, dpi=300)
plt.show()

print(f"\nTime plot saved to: {time_plot_path}")
print(f"FFT plot saved to: {fft_plot_path}")