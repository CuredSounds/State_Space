import librosa
import librosa.display
import numpy as np
import matplotlib.pyplot as plt

"""
Librosa & Audio FFT Tutorial
----------------------------
Goal: Use librosa to analyze audio signals using the Short-Time Fourier Transform (STFT).
STFT is essentially performing FFTs over small windows of time to see how frequencies change.
"""

def librosa_tutorial():
    print("Generating synthetic audio signal...")
    # 1. Generate a synthetic signal (Chirp: a signal that increases in frequency)
    sr = 22050  # Standard sampling rate for librosa
    duration = 2.0
    t = np.linspace(0, duration, int(sr * duration))
    
    # Frequency goes from 440Hz (A4) to 880Hz (A5)
    signal = np.sin(2 * np.pi * (440 + 220 * t) * t)

    # 2. Perform Short-Time Fourier Transform (STFT)
    # This gives us a 2D array: (Frequencies x Time)
    D = librosa.stft(signal)
    S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)

    # 3. Visualization
    plt.figure(figsize=(12, 8))

    # Plot the Waveform
    plt.subplot(2, 1, 1)
    librosa.display.waveshow(signal, sr=sr)
    plt.title("Waveform (Time Domain)")
    plt.ylabel("Amplitude")

    # Plot the Spectrogram
    plt.subplot(2, 1, 2)
    img = librosa.display.specshow(S_db, x_axis='time', y_axis='hz', sr=sr)
    plt.colorbar(img, format='%+2.0f dB')
    plt.title("Spectrogram (Frequency vs Time)")
    
    plt.tight_layout()
    output_file = "librosa_tutorial_plot.png"
    plt.savefig(output_file)
    print(f"Tutorial complete. Visualized spectrogram saved to '{output_file}'")

if __name__ == "__main__":
    librosa_tutorial()
