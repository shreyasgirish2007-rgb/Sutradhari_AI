
from pathlib import Path
from pydub import AudioSegment
from pydub.silence import detect_silence

# ==========================================
# SUTRADHARI AI - AUDIO PROCESSOR
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FFMPEG_PATH = (
    PROJECT_ROOT
    / "07_Environment"
    / "ffmpeg"
    / "bin"
    / "ffmpeg.exe"
)

AudioSegment.converter = str(FFMPEG_PATH)

# Natural editing settings
MIN_SILENCE_LENGTH = 1500       # Detect pauses above 1.5 seconds
SILENCE_THRESHOLD = 16          # dB below average audio level
TARGET_PAUSE_LENGTH = 700       # Preserve 0.7 seconds of long silence
CROSSFADE_LENGTH = 20            # Smooth audio transitions


def analyse_audio(file_path):

    file_path = Path(file_path)

    if not file_path.exists():
        print("ERROR: Audio file not found!")
        return

    audio = AudioSegment.from_file(str(file_path))

    print("\n===== SUTRADHARI AI =====")
    print("AUDIO ANALYSIS STARTED")
    print("=========================")

    print(f"\nFilename: {file_path.name}")
    print(f"Duration: {len(audio) / 1000:.2f} seconds")
    print(f"Channels: {audio.channels}")
    print(f"Sample Rate: {audio.frame_rate} Hz")

    if audio.dBFS == float("-inf"):
        print("ERROR: Audio contains no usable sound.")
        return

    silence_regions = detect_silence(
        audio,
        min_silence_len=500,
        silence_thresh=audio.dBFS - SILENCE_THRESHOLD
    )

    print("\n===== SILENCE DETECTION =====")

    for start, end in silence_regions:
        print(
            f"Silence: {start / 1000:.2f}s "
            f"to {end / 1000:.2f}s"
        )

    print("\nAUDIO ANALYSIS COMPLETED!")

    return audio


def natural_silence_removal(audio):

    print("\n===== NATURAL SILENCE REMOVAL =====")

    if audio.dBFS == float("-inf"):
        raise ValueError("Cannot process completely silent audio.")

    silence_regions = detect_silence(
        audio,
        min_silence_len=MIN_SILENCE_LENGTH,
        silence_thresh=audio.dBFS - SILENCE_THRESHOLD,
        seek_step=10
    )

    if not silence_regions:
        print("No long unnecessary pauses detected.")
        return audio

    processed_audio = AudioSegment.empty()
    previous_end = 0
    removed_time = 0

    for start, end in silence_regions:

        # Add audio before the detected silence
        processed_audio += audio[previous_end:start]

        silence_duration = end - start

        if silence_duration > TARGET_PAUSE_LENGTH:

            # Preserve a natural pause in the middle
            pause = audio[
                start + (silence_duration - TARGET_PAUSE_LENGTH) // 2:
                start + (silence_duration + TARGET_PAUSE_LENGTH) // 2
            ]

            processed_audio += pause

            removed_time += silence_duration - TARGET_PAUSE_LENGTH

            print(
                f"Reduced pause: {silence_duration / 1000:.2f}s "
                f"-> {TARGET_PAUSE_LENGTH / 1000:.2f}s"
            )

        else:
            processed_audio += audio[start:end]

        previous_end = end

    # Add remaining audio
    processed_audio += audio[previous_end:]

    print(f"\nTotal silence reduced: {removed_time / 1000:.2f}s")

    return processed_audio


def process_audio(file_path):

    file_path = Path(file_path)

    audio = analyse_audio(file_path)

    if audio is None:
        return

    original_duration = len(audio) / 1000

    final_audio = natural_silence_removal(audio)

    final_duration = len(final_audio) / 1000

    # Output directory
    output_folder = PROJECT_ROOT / "03_Processed_Audio"
    output_folder.mkdir(parents=True, exist_ok=True)

    output_path = (
        output_folder /
        f"{file_path.stem}_natural.wav"
    )

    # Export processed audio
    final_audio.export(
        str(output_path),
        format="wav"
    )

    print("\n===== PROCESSING COMPLETED =====")
    print(f"Original Duration: {original_duration:.2f}s")
    print(f"Final Duration: {final_duration:.2f}s")
    print(f"Time Saved: {original_duration - final_duration:.2f}s")
    print(f"\nSaved File: {output_path}")

    print("\nSUTRADHARI AI AUDIO PROCESSOR FINISHED!")


if __name__ == "__main__":

    audio_path = input(
        "\nEnter the complete path of your audio file: "
    ).strip().strip('"')

    process_audio(audio_path)
