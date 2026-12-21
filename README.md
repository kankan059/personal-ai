# Mira 8.1

**A local Windows assistant for learning, coding and voice conversations in English and Hinglish.**

Ask questions about a screenshot, work through a C++ exercise, practise spoken English or save a lesson as Markdown, PDF or DOCX. Mira runs inference on your computer using Ollama and OpenVINO.

[Install](#install-on-windows) · [First session](#first-session) · [Models](#models-and-hardware) · [Privacy](#privacy-and-storage) · [Troubleshooting](#troubleshooting)

## Install on Windows

Use 64-bit Windows 11 with **WinGet**, an internet connection for installation and approximately **15 GB of free disk space**. The reference laptop has 16 GB of RAM, a Core Ultra 5 125H, Intel Arc graphics and Intel AI Boost. Performance depends on the hardware and drivers. Intel acceleration is optional.

### Recommended · Windows installer

1. [Download Mira Setup for Windows x64](https://github.com/kankan059/personal-ai/releases/latest/download/Mira-Setup-8.1.0-x64.exe) from [GitHub Releases](https://github.com/kankan059/personal-ai/releases).
2. Run the installer. Keep **Create a Mira shortcut on my desktop** and **Install dependencies and download AI models now** selected. Leave the download window open.
3. Launch **Mira** from the Desktop or Start menu. Use **Repair Mira** from the Start menu if a download fails.

This installer is unsigned. Windows SmartScreen may display a warning. Check the source and compare the SHA-256 digest with the release checksum before running it. The installer needs internet during setup. Uninstalling retains local data and downloaded dependencies under the installation directory.

### Option A · Source ZIP

1. [Download the source ZIP](https://github.com/kankan059/personal-ai/archive/refs/heads/main.zip) and extract it into a writable folder.
2. Double-click **Setup.cmd**. Read the installation notice and press a key. Windows may prompt for installation approval.
3. Wait for the ready message. Double-click **Start Behen AI.cmd**.

### Option B · Clone with Git

```powershell
git clone https://github.com/kankan059/personal-ai.git
cd personal-ai
.\Setup.cmd
& ".\Start Behen AI.cmd"
```

### What setup installs

- Python 3.12 x64 and Ollama through WinGet when missing. These are installed on Windows.
- An isolated `.venv` for the Python dependencies and a local Silero VAD package for speech detection.
- Whisper, Supertonic, Kokoro, two vision models and laughter clips. The installer checks 89 files against [models.lock.json](models.lock.json) by size and SHA-256.
- Qwen3 4B and 1.7B in Ollama’s local model store. Already installed models are reused.

The final step runs a UI smoke test. Keep the folder in its final location before setup. You can rerun setup after an interrupted download. For automated installs, `Setup.cmd --yes` skips the console pauses.

**After setup**, use the launcher directly. Local chat, voice, vision and document retrieval require no paid API or network connection. Installation, updates and external websites require internet access.

## First session

| Goal | Where to start |
| --- | --- |
| Learn a concept | Open **DSA**, type “Start with Day 1”, then use **Quiz me**, **Hint** or **Solution**. |
| Change the teaching style | Open **Instructions** and try “Explain the idea first, then trace a small example.” |
| Talk hands-free | Select your microphone and click **Talk**. Use **Esc** to stop. Headphones help prevent echo. |
| Ask about an image | Choose **Vision**, open a picture or capture the screen, review it and ask a question. |
| Study a file | Use **Brain → Import file** for PDF, DOCX, Markdown or text. Scanned PDFs need OCR first. |
| Save a lesson | Choose **Save notes**, review the draft and select Markdown, PDF or DOCX. |
| Continue later | Choose **Brain → Save checkpoint**. In a new chat, ask to resume the topic. |
| Check performance | Click **Usage** for system-wide CPU, GPU, NPU and RAM charts. |

**Brain** controls the text model, answer review and memory. **Performance** controls speech, laughter and optional voice interruption. **Vision** has its own Quality and Light settings.

## Models and hardware

| Workload | Components | Execution |
| --- | --- | --- |
| Chat and lessons | [Qwen3](https://ollama.com/library/qwen3) 4B or 1.7B | Local Ollama |
| Speech recognition | OpenVINO [Whisper Small](https://huggingface.co/OpenVINO/whisper-small-fp16-ov) and [Tiny](https://huggingface.co/OpenVINO/whisper-tiny-fp16-ov), Silero VAD | NPU encoder when available, CPU fallback |
| Speech synthesis | [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) and [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) | CPU with optional GPU vocoder |
| Image questions | [Qwen3-VL 2B](https://huggingface.co/OpenVINO/Qwen3-VL-2B-Instruct-int4-ov) and [InternVL2 1B](https://huggingface.co/OpenVINO/InternVL2-1B-int4-ov) | GPU with CPU fallback on load failure |
| Screenshot text | Windows OCR and a sharpening filter | NPU or CPU preprocessing |

Quality favours larger models. Light reduces memory use. A cold model load can take longer than later requests. Generated answers and second-pass reviews can both be wrong. Check code and calculations before relying on them.

## Privacy and storage

| Local path | Contents |
| --- | --- |
| `conversations.sqlite3` | Chat history, tasks and learning progress |
| `memory6.sqlite3` | Saved facts, corrections, checkpoints and indexed document text |
| `settings.json` | Preferences, personal instructions and reminders |
| `Notes/` and `Exports/` | Files you explicitly save |
| `course-root.local` | Optional path to your own course folder |

The databases are local and unencrypted. Deleting a chat does not delete separately saved memories or exported files. Use **Brain → Forget** to remove indexed material. Voice recordings and image attachments are not automatically saved as chat files. Transcripts and replies can contain sensitive information.

The repository excludes private data, installed dependencies and model binaries. Back up your local data before moving the installation. Recreate the virtual environment with Setup.cmd after moving to another computer.

## Troubleshooting

- **WinGet missing** — Install Windows App Installer, or install [Python 3.12](https://www.python.org/downloads/windows/) with Tcl/Tk and [Ollama](https://ollama.com/download/windows) manually. Reopen the terminal and rerun setup.
- **Download failed** — Check disk space and access to PyPI, Hugging Face, GitHub, Freesound and Ollama. Rerun setup. A hash mismatch stops installation.
- **Chat unavailable** — Run `ollama list` and check that the local service is reachable on port 11434.
- **No sound or microphone** — Check Windows microphone permissions and the selected input. Disable interruption if speaker echo cuts replies short.
- **PDF export unavailable** — Install Microsoft Edge or Chrome. Desktop Word is an optional fallback.
- **Missing course files** — Personal DSA and PostgreSQL notes are not distributed. Import your own materials or configure `course-root.local`. The Day 1 starter lesson is built in.

## Development

The current entry point is [mira_v4.py](mira_v4.py). The filename is retained for launcher compatibility. [brain.py](brain.py) handles chat, [study.py](study.py) routes lessons, [memory6.py](memory6.py) handles retrieval and [vision8.py](vision8.py) handles images.

Run these checks from the project folder after setup.

```powershell
.\.venv\Scripts\python.exe -X utf8 mira_v4.py --test
.\.venv\Scripts\python.exe -X utf8 mira_v4.py --test-call
.\.venv\Scripts\python.exe -X utf8 -m unittest test_memory6 test_layout test_v7 test_mira51
```

The call test is simulated. Some additional audio tests use a private `sample.wav` fixture that is intentionally excluded from Git.

### Build the installer

Install Inno Setup 6, then run `.\packaging\build.ps1` from a clean checkout. The build stages tracked files from Git HEAD and writes the installer and SHA-256 checksum to `dist`. Use a fresh staging directory for each build.

## Third-party assets

Model weights and dependencies retain their upstream licenses. Review the linked model cards before redistribution or commercial use. The two laughter clips are CC0 recordings by [Reitanna](https://freesound.org/people/Reitanna/sounds/323702/) and [OwlStorm](https://freesound.org/people/OwlStorm/sounds/151223/).
