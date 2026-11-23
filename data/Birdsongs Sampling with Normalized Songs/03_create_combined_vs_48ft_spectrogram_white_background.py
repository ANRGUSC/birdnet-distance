"""Compare combined playback and a 48-ft STM32 recording in black-on-white.

Outputs a full-length overview and a detailed zoom around the loudest 48-ft
recording window. Each spectrogram is independently background-subtracted and
scaled for VISUAL clarity, not for absolute signal-level comparison.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
from matplotlib.colors import PowerNorm
from matplotlib.ticker import MultipleLocator
from scipy import signal

ROOT = Path(__file__).resolve().parent
COMBINED_FILE = ROOT / "Combined_Bird_Calls.wav"
RECORDING_48FT_FILE = ROOT / "Distance_Recordings" / "D07_48FT.WAV"
OUTPUT_FOLDER = ROOT / "Segmentation_Results"

MAX_FREQUENCY_HZ = 16000
NPERSEG = 2048
HOP_SAMPLES = 256
ZOOM_SECONDS = 3.0
# Set ZOOM_START_SECONDS to a number (e.g. 35.0) to inspect a specific interval.
# None automatically selects a high-activity interval from the 48-ft recording.
ZOOM_START_SECONDS = None

# Values (dB) above each frequency bin's typical background level.
# More aggressive white background: increase BACKGROUND_CUTOFF_DB (e.g. 10).
BACKGROUND_CUTOFF_DB = 6.0
DISPLAY_RANGE_DB = 30.0
CONTRAST_GAMMA = 1.4
DPI = 180


def load_mono(path: Path) -> tuple[np.ndarray, int]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing WAV: {path}")
    audio, sample_rate = sf.read(path, dtype="float32", always_2d=True)
    if audio.shape[1] != 1:
        raise ValueError(f"Expected mono WAV: {path.name}; got {audio.shape[1]} channels")
    data = audio[:, 0]
    if data.size < NPERSEG:
        raise ValueError(f"Recording is too short: {path.name}")
    return data, int(sample_rate)


def spectrogram(audio: np.ndarray, sample_rate: int):
    frequencies, times, stft = signal.stft(
        audio - float(np.mean(audio)),
        fs=sample_rate,
        window="hann",
        nperseg=NPERSEG,
        noverlap=NPERSEG - HOP_SAMPLES,
        boundary=None,
        padded=False,
    )
    keep = frequencies <= min(MAX_FREQUENCY_HZ, sample_rate / 2)
    magnitude_db = 20.0 * np.log10(np.maximum(np.abs(stft[keep]), 1e-12))
    return frequencies[keep], times, magnitude_db.astype(np.float32)


def enhance_for_display(db: np.ndarray) -> np.ndarray:
    # Subtract typical energy at EACH frequency (reduces steady broadband noise).
    # Dynamic data are preserved; the transform is visualization only.
    background = np.median(db, axis=1, keepdims=True)
    above_background = db - background - BACKGROUND_CUTOFF_DB
    return np.clip(above_background, 0, DISPLAY_RANGE_DB)


def strongest_window(times: np.ndarray, db: np.ndarray, seconds: float) -> float:
    # Pick a region with relatively strong spectral changes in the recording.
    enhancement = enhance_for_display(db)
    activity = np.mean(enhancement, axis=0)
    frames = max(1, int(round(seconds / np.median(np.diff(times)))))
    frames = min(frames, len(activity))
    sums = np.convolve(activity, np.ones(frames, dtype=np.float32), mode="valid")
    index = int(np.argmax(sums))
    return max(0.0, float(times[index]) - 0.5 * NPERSEG / (times.size / max(times[-1], 1)))


def render_panel(ax, freqs, times, levels, title, xmin, xmax):
    # Grayscale: low/typical noise is white; stronger, transient energy is black.
    im = ax.pcolormesh(
        times, freqs, levels,
        cmap="gray_r",
        norm=PowerNorm(gamma=CONTRAST_GAMMA, vmin=0, vmax=DISPLAY_RANGE_DB),
        shading="auto", rasterized=True,
    )
    ax.set_facecolor("white")
    ax.set_title(title, fontsize=11)
    ax.set_ylabel("Frequency (Hz)")
    ax.set_ylim(0, min(MAX_FREQUENCY_HZ, freqs[-1]))
    ax.set_xlim(xmin, xmax)
    ax.grid(False)
    return im


def save_plot(combined, recorded, duration_a, duration_b, path, xmin, xmax, zoom):
    fig, axes = plt.subplots(2, 1, figsize=(17, 8), sharex=True, constrained_layout=True)
    fig.patch.set_facecolor("white")
    render_panel(axes[0], *combined,
                 f"Combined playback ({duration_a:.1f} s)", xmin, xmax)
    render_panel(axes[1], *recorded,
                 f"STM32 recording at 48 ft ({duration_b:.1f} s)", xmin, xmax)
    axes[1].set_xlabel("Time (seconds)")
    if zoom:
        axes[1].xaxis.set_major_locator(MultipleLocator(0.25 if xmax - xmin <= 5 else 1.0))
    else:
        axes[1].xaxis.set_major_locator(MultipleLocator(10.0))
    fig.suptitle("Bird-call spectrogram: dark signals on white background", fontsize=14)
    fig.savefig(path, dpi=DPI, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {path}")


def main():
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    audio_a, fs_a = load_mono(COMBINED_FILE)
    audio_b, fs_b = load_mono(RECORDING_48FT_FILE)
    duration_a = len(audio_a) / fs_a
    duration_b = len(audio_b) / fs_b

    print("Computing spectrograms...")
    freq_a, time_a, db_a = spectrogram(audio_a, fs_a)
    freq_b, time_b, db_b = spectrogram(audio_b, fs_b)

    combined = (freq_a, time_a, enhance_for_display(db_a))
    recorded = (freq_b, time_b, enhance_for_display(db_b))

    save_plot(combined, recorded, duration_a, duration_b,
              OUTPUT_FOLDER / "Combined_vs_48ft_white_full.png",
              0, max(duration_a, duration_b), zoom=False)

    if ZOOM_START_SECONDS is None:
        # Use the STM32 recording to identify a window with clear activity.
        activity = np.mean(recorded[2], axis=0)
        frame_count = max(1, int(round(ZOOM_SECONDS * fs_b / HOP_SAMPLES)))
        frame_count = min(frame_count, len(activity))
        running_sum = np.convolve(activity, np.ones(frame_count, dtype=np.float32), mode="valid")
        start_index = int(np.argmax(running_sum))
        start = max(0., float(time_b[start_index] - NPERSEG / (2 * fs_b)))
    else:
        start = float(ZOOM_START_SECONDS)
    start = min(start, max(0., min(duration_a, duration_b) - ZOOM_SECONDS))

    save_plot(combined, recorded, duration_a, duration_b,
              OUTPUT_FOLDER / "Combined_vs_48ft_white_zoom.png",
              start, start + ZOOM_SECONDS, zoom=True)
    print(f"Zoom interval: {start:.2f}–{start + ZOOM_SECONDS:.2f} seconds")
    print("NOTE: Each panel has its own frequency-wise background subtraction.")
    print("      Darker pixels show relative features, not comparable absolute dB levels.")


if __name__ == "__main__":
    main()
