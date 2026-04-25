import mido


# Convert MIDI note number to frequency (Hz)
def midi_to_freq(midi_note):
    return round(440 * (2**((midi_note - 69) / 12)))


freq_memo: list[int] = []  # Memoization for frequencies
duration_memo: list[int] = []  # Memoization for durations


# Extract melody and note durations
def extract_melody(midi_file, bpm=180, step_ms=5):
    mid = mido.MidiFile(midi_file)
    melody = []
    durations = []

    beat_duration = 60000 / bpm  # Convert BPM to ms per beat

    current_time = 0
    active_notes = {}

    for msg in mid.tracks[0]:
        current_time += msg.time

        if msg.type == 'note_on' and msg.velocity > 0:
            freq = midi_to_freq(msg.note)
            if freq not in freq_memo:
                freq_memo.append(freq)  # Store unique frequencies

            active_notes[msg.note] = (freq, current_time)

        elif msg.type == 'note_off' or (msg.type == 'note_on'
                                        and msg.velocity == 0):
            if msg.note in active_notes:
                freq, start_time = active_notes.pop(msg.note)
                duration = (current_time -
                            start_time) * beat_duration / mid.ticks_per_beat
                duration = max(step_ms, round(duration / step_ms) * step_ms)

                if duration not in duration_memo:
                    duration_memo.append(duration)  # Store unique durations

                melody.append(freq_memo.index(freq))  # Store frequency index
                durations.append(
                    duration_memo.index(duration))  # Store duration index

    return melody, durations


# Format as a SINGLE-LINE C array
def format_c_arrays(melody, durations):
    freq_memo_array = f"const int freq_memo[] = {{ " + ", ".join(
        map(str, freq_memo)) + " };"
    duration_memo_array = f"const int duration_memo[] = {{ " + ", ".join(
        map(str, duration_memo)) + " };"
    melody_array = f"const int melody[] = {{ " + ", ".join(map(str,
                                                               melody)) + " };"
    duration_array = f"const int durations[] = {{ " + ", ".join(
        map(str, durations)) + " };"

    return freq_memo_array + "\n" + duration_memo_array + "\n" + melody_array + "\n" + duration_array


# Run conversion
midi_file = "Wii Shop Channel(1).mid"
melody, durations = extract_melody(midi_file, bpm=148, step_ms=5)
c_code = format_c_arrays(melody, durations)

print(c_code)
