# Sutradhari AI

Sutradhari AI is a personal audio editing and storytelling project. The current Python code analyzes audio and reduces long pauses while preserving natural narration.

## Source files

- `main.py` – project entry message
- `audio_processor.py` – audio analysis and pause reduction
- `requirements.txt` – Python dependencies

## Setup

Use Python 3.11 and install the packages listed in `requirements.txt`. The audio processor expects FFmpeg at `07_Environment/ffmpeg/bin/ffmpeg.exe`; that bundled local environment is excluded from this repository. Provide an audio file path when running the processor.

## Data

Dataset folders and local recordings are intentionally excluded from this repository. `.gitignore` protects dataset folders, local media, virtual environments, and machine-specific settings.
