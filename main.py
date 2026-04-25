import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as signal


def extract_frequencies(wav_file, frame_duration=0.05):
    sample_rate, data = wav.read(wav_file)
    if data.ndim > 1:  # Convert stereo to mono
        data = np.mean(data, axis=1)

    frame_size = int(sample_rate * frame_duration)
    freqs = []

    for i in range(0, len(data), frame_size):
        frame = data[i:i + frame_size]
        if len(frame) < frame_size:
            break

        # Compute FFT and find the dominant frequency
        fft_result = np.abs(np.fft.rfft(frame))
        freq_bins = np.fft.rfftfreq(frame_size, d=1 / sample_rate)
        dominant_freq = freq_bins[np.argmax(fft_result)]
        freqs.append(int(dominant_freq))  # Convert to int for C array

    return freqs


# Convert to a C array
def format_c_array(freqs, var_name="melody"):
    chunks = [freqs[i:i + 10]
              for i in range(0, len(freqs), 10)]  # Split into lines
    c_array = f"const int {var_name}[] = {{"
    c_array += ",".join(", ".join(map(str, chunk)) for chunk in chunks)
    c_array += "};"
    return c_array


# Run conversion
wav_file = "output_8k.wav"
frequencies = extract_frequencies(wav_file)
c_code = format_c_array(frequencies)
print(c_code)
