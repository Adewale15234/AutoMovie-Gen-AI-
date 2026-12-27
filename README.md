# automovie
Ai YouTube videos generator 
# AutoMovie — AI YouTube Video Generator (Local Ollama Edition)

AutoMovie is a Flask-based web studio (`main.py`) that turns a topic into a multi-chapter outline, writes chapters section-by-section, synthesizes narration with `edge-tts`, fetches stock clips via Pexels, and renders MP4 videos locally with MoviePy and FFmpeg. This setup runs LLM inference locally through **Ollama** (`llama3.2:3b`) so outline and chapter generation can run without paid OpenRouter credits.

## Features

- **Project & Outline Builder**: Creates SQLite-backed projects (`narrative_studio_pro.db`) and normalizes chapter headings for reliable parsing.
- **Multi-Part Chapter Writer**: Generates each chapter from its sub-beats while maintaining a rolling narrative summary.
- **Local LLM Support**: Uses Ollama (`http://127.0.0.1:11434/api/chat`) by default, with optional OpenRouter configuration via environment variables.
- **Voiceover Export**: Generates MP3 narration in `static/` using Microsoft Edge Neural voices (`edge-tts`).
- **Stock Video & MP4 Rendering**: Queries Pexels for landscape clips, downloads scene assets to `static/temp`, and merges audio/video into `static/Rendered_Project_*.mp4`.
- **Document Export**: Exports generated chapters to `.docx` via `/download/docx/<project_id>`.

## Requirements

- **OS**: Windows 10/11 (tested in Command Prompt)
- **Python**: 3.10+ with a virtual environment (`.venv`)
- **External Binaries**:
  - **Ollama** (with `llama3.2:3b` pulled)
  - **FFmpeg** (used by MoviePy for encoding/decoding)
  - **eSpeak-NG** (if required by local speech/audio tooling in your environment)
- **Python Packages**: `flask`, `requests`, `edge-tts`, `python-docx`, `moviepy`

## Quick Start (Windows)

1. **Install Ollama and pull the local model** (use the full path if `ollama` is not yet in `PATH`):
   ```cmd
   winget install Ollama.Ollama --accept-source-agreements --accept-package-agreements
   "%LocalAppData%\Programs\Ollama\ollama.exe" pull llama3.2:3b
   start "" "%LocalAppData%\Programs\Ollama\ollama.exe" serve