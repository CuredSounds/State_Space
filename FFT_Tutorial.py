import numpy as np
import matplotlib.pyplot as plt

"""
FFT Practice Tutorial
---------------------
Goal: Learn how to transform a signal from the Time Domain to the Frequency Domain.
"""

def fft_tutorial():
    # 1. Setup Parameters
    fs = 1000       # Sampling frequency (Hz)
    T = 1.0         # Duration (seconds)
    n = int(fs * T) # Total number of samples
    t = np.linspace(0, T, n, endpoint=False) # Time vector

    # 2. Create a Signal
    # Let's mix two sine waves: 50Hz and 120Hz
    sig1 = np.sin(2 * np.pi * 50 * t)
    sig2 = 0.5 * np.sin(2 * np.pi * 120 * t)
    
    # Add some random noise
    noise = 0.7 * np.random.randn(n)
    
    signal = sig1 + sig2 + noise

    # 3. Perform the FFT
    # Returns complex numbers representing magnitude and phase
    fft_result = np.fft.fft(signal)
    
    # Calculate frequency axis
    frequencies = np.fft.fftfreq(n, 1/fs)

    # 4. Process for Visualization
    # We only care about the absolute value (magnitude) 
    # and only the positive half of the frequencies.
    magnitude = np.abs(fft_result)
    
    # Filter for positive frequencies only
    pos_mask = frequencies >= 0
    plot_freqs = frequencies[pos_mask]
    plot_mags = magnitude[pos_mask]

    # 5. Plotting
    plt.figure(figsize=(12, 6))

    # Time Domain Plot
    plt.subplot(2, 1, 1)
    plt.plot(t[:200], signal[:200]) # Plot first 200 samples for clarity
    plt.title("Time Domain (First 200 samples)")
    plt.xlabel("Time [s]")
    plt.ylabel("Amplitude")

    # Frequency Domain Plot
    plt.subplot(2, 1, 2)
    plt.plot(plot_freqs, plot_mags)
    plt.title("Frequency Domain (FFT)")
    plt.xlabel("Frequency [Hz]")
    plt.ylabel("Magnitude")
    plt.xlim(0, 250) # Focus on the area where our signals are
    plt.grid(True)

    plt.tight_layout()
    print("Saving tutorial_plot.png...")
    plt.savefig("fft_tutorial_plot.png")
    print("Tutorial complete. Check 'fft_tutorial_plot.png' to see the results!")

if __name__ == "__main__":
    fft_tutorial()
