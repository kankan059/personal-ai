# Mira 8.1 • Offline study and desktop assistant

Mira is a Windows desktop project for English and Hinglish conversations, coding lessons, voice calls and local image analysis. The app uses Python 3.12, Tkinter, Ollama and OpenVINO.

**Source-only repository.** A fresh clone needs the Python dependencies and model assets before launch. Chat history, personal instructions, private course notes, databases, audio samples and downloaded models are excluded. The launch scripts assume Python is installed under C:\Python312. See the V6 through V8.1 sections below for the current features.

On an installed copy, run **Start Behen AI.cmd**. To keep course notes elsewhere, put the absolute path of their folder on one line in a local file named **course-root.local**. Without it, Mira searches the parent folder. Audio tests require a local 16 kHz mono PCM speech sample named **sample.wav**.


## V4.2 • Offline document export
Click Save notes on a reply, or type a topic and press Make notes. Use Edit MD to adjust the document and Preview to inspect it. Save .md, Save PDF and Save DOCX each write a separate copy in Notes. The chat Export button still saves a transcript. Include “with a table and code example” in the request to ask for both. The PDF uses local Edge or Chrome with a temporary profile and blocked external content. Desktop Word is a fallback. DOCX uses the local docdeps folder. No paid service or remote conversion is required. See notebook.py, note_export.py, local_print.py and reply_layout.py.


## V4.1 • Markdown notebook

Type “Make .md notes on Git Day 1” or enter a topic and click **Make notes**. In the preview, choose **Edit MD**, check the content and click **Save .md**. Use **Save notes** below any reply to turn it into a note. **My files** opens the local Notes folder. Saved notes get a date prefix and a new suffix on duplicate names. The draft also remains in chat. Deleting a chat does not delete a separately saved note. Enter sends and Shift + Enter inserts a new line. **Copy code** copies a fenced code block.

The notebook.py module implements the Markdown workflow. Run python -X utf8 test_notebook.py to test the preview and save path. The Git Day 1 example lives in Notes/Git-Day-01.md. Notes, settings, chat databases and model assets are excluded from Git by default. A source-only clone requires the local dependencies and models.


**Start here.** Open the `behen ai` folder and double-click **Start Behen AI.cmd**. Look for **Mira 8.1** in the title bar. No ChatGPT subscription, API key or monthly credits are required for the installed local features. You can use Mira after your plan expires.

**Aaj ka first step:** Pick one topic, predict an answer before asking for help, then save what you learned. Even 15 minutes counts.

[Moving Mira](#moving-mira) · [PDF and Word](#pdf-and-word) · [Learning to modify Mira](#learning-to-modify-mira)

## Your first five minutes

1. Close older Mira windows. Run one copy so reminders and settings stay in sync.
2. Click **New chat**, type `check RAM then check battery` and press Enter. Use Shift + Enter for a new line.
3. Try `Explain the difference between a stack and a queue with one everyday example.` The first AI answer can take longer while Ollama loads the model.
4. Choose **DSA** or **PostgreSQL** in Study Room. Choose **Notes** to check that your course files are visible. Reopen a recent conversation to continue it.
5. To speak, press **Talk** once and wait for **Listening**. Pause between turns. **Esc** or **End call** stops the call.

To make launching easier, right-click the launcher in File Explorer, choose **Show more options → Send to → Desktop (create shortcut)** if available. Create this shortcut after choosing a permanent folder.

## What you can do

| Goal | Where to start | Try this |
|---|---|---|
| Learn C++ DSA | DSA | “Explain vector capacity using 4, 8 and 12. Let me predict the output before you reveal it.” |
| Practise SQL | PostgreSQL | “Give me one CampusStay ALTER TABLE question. Wait for my query before explaining.” |
| Learn another topic | Learn anything | “I am new to networking. Explain DNS using one analogy, then quiz me.” |
| Improve spoken English | English practice → Talk | “Interview me for a junior developer role. Correct one grammar mistake per turn.” |
| Debug code | Code workspace | Open a UTF-8 file or paste a snippet. Select relevant lines and choose **Review selection**. |
| Plan the day | New chat | `add task revise recursion then show tasks` or `remind me in 20 minutes to stretch` |
| Inspect your PC | System Doctor | `My laptop is slow` or `PostgreSQL not starting` |
| Understand an error | Read screen | Put the error on the primary display, hide private data, review the captured English text and send only what you want explained. |

**Know the limits.** Code review can be wrong. Check Python syntax only parses Python. It does not run your programs or queries. The source editor saves a new text copy. Mira can open Calculator, Notepad, VS Code and Downloads. It cannot operate every app, search the live web offline or fix every computer issue.

### A routine you can repeat

- **5 minutes** — Open yesterday’s chat. Explain a concept in your own words before reading the answer.
- **15 minutes** — Solve one problem. Use **Hint** if stuck, then **Solution** to compare. Run your own trusted code in your normal environment.
- **5 minutes** — Use **Log topic** to write one concrete learning point and one doubt. **Progress** shows what you recorded.
- **5 minutes** — Explain your solution aloud in English. Ask for a simpler version and practise it once.

Example learning log: “I can trace push_back. I still confuse reserve and resize. Next time ask me to predict vector size.”

## Make Mira respond your way

Use **Instructions** for general preferences. Use **Style** for a teaching preference shared across Study Room subjects. Try this:

> Use the language of my question. Assume I am learning. Explain why, give one small example, then let me try. In DSA use C++11. In SQL use PostgreSQL. Correct mistakes gently. If uncertain, say what I should verify.

A useful prompt gives a **goal, current level, constraints and desired output**. Example:

> I understand loops but struggle with recursion. Trace factorial(4) in C++11. Show each call and return in a table. End with one question. Do not give its answer yet.

Chats and learning logs are local memory. The model does not retrain itself when you talk. Only selected messages and excerpts fit into each reply. For a long project, keep a short summary and paste it into a fresh chat when needed.

## Voice controls

- Prefer **Microphone Array** on this laptop. It captured more words than the TRIGGR headset in earlier comparisons. Retest with `Compare microphones.cmd` if your surroundings change. Each Start records eight seconds in memory.
- Select **English** for English or **Hinglish** for mixed speech. English practice always listens in English. Turn on **Review speech** to correct text before it goes to chat. Isolated “thank you” can be filtered automatically.
- **Wake standby** asks before listening in the background. Say “Hey Meera” alone, wait for the window and **Listening**, then speak your task. Restore the window to cancel standby. Closing the app stops wake detection.
- Keep Mira open for reminders. Use **Replay** for the last answer. If voice makes work slow, use typed chat with **Voice** unchecked.

## PDF and Word

**Export saves a text transcript. Save MD saves an individual Markdown note.** You can still produce DOCX and PDF offline using desktop Microsoft Word if activated.

1. Ask Mira to draft the document, for example “Write a two-page revision sheet on recursion with headings, examples and five questions.”
2. Select and copy just the answer from chat. To keep the whole conversation instead, click **Export**, approve it and open the text file under `Exports`. If Word asks about encoding, choose UTF-8.
3. Paste into a blank Word document. Remove any chat labels. Apply Heading styles and a fixed-width font such as Consolas to code. Check facts and page breaks.
4. Use **File → Save As → Word Document (*.docx)**. Keep this editable version.
5. Use **File → Save As → PDF (*.pdf)** or **File → Export → Create PDF/XPS**. Open the PDF and check Hindi text, code wrapping and page breaks.

Renaming a .txt extension does not convert the file. If Word editing is unavailable, Microsoft Print to PDF can produce a PDF from a printable text editor.

## Moving Mira

**Yes, on this laptop you can move it. Copy first, test, then decide what to do with the old copy.** Moving is optional. The launcher uses its own folder, and the notes are read from its parent.

1. End calls, close all Mira windows and wait for any export to finish. Make a backup before changing paths. Pick a local writable folder outside cloud sync if privacy matters.
2. Copy the **entire** `behen ai` folder, including model files, databases, subfolders and launchers. Do not move only the .cmd file.
3. For example, create this layout on E drive. Copy the six notes from the original GROWTH folder next to `behen ai`. Use the exact filenames.

```text
E:\MyLearning\
    Day-2-Practice-11.md
    Day-2-Summation-Notes.md
    Day-03-DSA.md
    Day-04-DSA.md
    PostgreSQL-Day-02.md
    PostgreSQL-Day-03.md
    behen ai\
        Start Behen AI.cmd
        mira_v4.py
        conversations.sqlite3
        ...all the other files and subfolders
```

4. Open the copied launcher. Confirm an old chat opens, DSA shows four files, PostgreSQL shows two, a typed AI question works, and Talk works. Recreate desktop shortcuts pointing to the new location.
5. Use only one copy going forward. The two copies will not automatically sync. Keep the backup until you trust the new copy.

**Moving to a new computer is different.** Python 3.12 at `C:\Python312\pythonw.exe`, Ollama, its `qwen3:4b` model, audio drivers and Windows OCR live outside the project. Copying the folder does not install those. The current launcher expects that Python path. Changing the drive on the same PC does not require moving Python or Ollama.

## Protect your work

| File or folder | What it contains |
|---|---|
| `conversations.sqlite3` | Chats, tasks, study subjects, progress and study preferences |
| `settings.json` if present | Name, instructions, notes and reminders |
| `Exports` if present | Separate text copies you saved |
| `deps`, `vocaldeps`, `vaddeps`, `whisper`, `whisper-small`, `phrases`, ONNX and BIN files | Local runtime and voice assets. Keep them together. |

Back up the whole folder while closed, including any database sidecar files. Chats and settings are not encrypted by Mira. Deleting a chat does not remove exported copies. Never upload the whole folder to another AI. Share [context.md](context.md) and only the code necessary for your question.

System Doctor reads local Windows information. Possible repairs include starting selected stopped services or clearing the DNS cache. Read the effect first. **No** cancels the repair. A stopped service can be intentional. Windows may deny access. See [V4-guide.md](V4-guide.md) for boundaries.

## Learning to modify Mira

Start with a backup. Make one small change and test it. Use VS Code or a plain-text editor and save Python files as UTF-8.

| What you want to change | Where to look |
|---|---|
| Assistant name, general instructions, teaching style | Try the UI first. No Python required. |
| Colours, button labels, call flow | `mira_v4.py`, starting with the colour constants and `submit` |
| AI tone and recent context | `brain.py` → `chat` and `workspace_v2.py` → `Store.context` |
| Course materials | `study.py` → `files` and `reference` |
| Instant starter exercises | `practice.py` → `starter` |
| Speech recognition and voice | `voice_gate.py` → `speech.py` → `speaker.py` |
| Diagnostics and permissions | `doctor.py`, `controls4.py` and `test_v4.py` |

**First project:** Add a Day 05 lesson. Create `Day-05-DSA.md` next to your Day 04 file, with a title and clear Markdown headings. In `study.py` find the DSA filename list and insert `'Day-05-DSA.md',` before the Day 04 entry. Restart Mira. Check that Notes shows five files and ask about a unique topic from the new lesson. The fixed Day 04 welcome example is separate in `mira_v4.py`.

**Second project:** Trace a prompt without changing anything. Search for `def submit`, then `def answer`, then `def chat`. Draw a diagram of how the question travels to Ollama and returns to the screen. Next, trace a DSA question through `study.teach`.

## If something breaks

In File Explorer open `behen ai`, click the address bar, type `powershell` and press Enter. Run only the command you need.

```powershell
# Check the installed model. Look for qwen3:4b.
ollama list

# Launch with errors visible, after closing the other window.
C:\Python312\python.exe -X utf8 mira_v4.py

# Run local checks. No real Windows repairs are performed.
C:\Python312\python.exe -X utf8 test_v4.py
C:\Python312\python.exe -X utf8 test_v2.py
C:\Python312\python.exe -X utf8 test_gate.py
```

If the launcher fails, check the Python path. If chat fails, start the installed Ollama application and retry. If Notes is empty, check the six parent-folder filenames. If a change breaks Mira, restore the edited source from backup without overwriting newer chats.

For the next developer or AI assistant, start with [context.md](context.md).


## Credits
- [Whisper Small OpenVINO](https://huggingface.co/OpenVINO/whisper-small-fp16-ov) and [Whisper Tiny](https://huggingface.co/OpenVINO/whisper-tiny-fp16-ov).
- [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0).
- [Giggle.ogg by Lomond](https://commons.wikimedia.org/wiki/File:Giggle.ogg), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Edited to a 1.47-second excerpt, faded, attenuated and converted to 24 kHz mono for giggle.wav and the preview.




## Mira V6 • Local brain

Launch Start Behen AI.cmd and open Brain in the top bar. Quality uses qwen3:4b. Light uses qwen3:1.7b. Performance controls speech separately. Both models must already be installed in local Ollama. Neither mode needs an API key.

- Add memory saves a personal preference. You can also type "remember that I like short examples".
- Thumbs up saves a preferred sample. Correct stores a correction linked to that question. You can also say "Correction, COUNT(column) skips nulls" immediately after a reply. Confirm the prompt.
- Check asks the selected local model to review a reply. It can make mistakes and does not browse or run code.
- Import file indexes text from a PDF, DOCX, MD or TXT file. Ask with a distinctive keyword from the text. Local matches list retrieved passages. Reimport after editing. Scanned PDFs need OCR before import.
- Brain > View shows saved items. Forget removes an item from retrieval. Original documents and chats remain separate. Delete a chat separately if needed.

Saved examples, corrections, facts, file paths and indexed text stay in memory6.sqlite3, a local unencrypted database excluded by *.sqlite*. Chat deletion does not erase feedback. Only selected matches are included in a prompt. This is retrieval, not retraining.

Run python -X utf8 bench6.py qwen3:4b qwen3:1.7b to repeat the small structured-output test. Run python -X utf8 -m unittest test_memory6 to test local retrieval.

## V7 local reasoning and memory

Open Brain to choose Off, Auto or Deep under Answer review. Auto adds a separate local solution pass for selected technical prompts. Deep applies it more broadly. Coaching, hints, simple exact calculations and direct device commands can skip this. Review is slower and the same model can make mistakes twice. Basic arithmetic, some integer-list slices and simple stack questions have local deterministic handlers.

Use Brain > Add memory for preferences. Search, select and edit saved memories or corrections. Pin up to three short facts that matter across subjects. Saved items are ranked by topic overlap using a small English/Hinglish synonym list. Only a bounded excerpt is included. Keep important details near the beginning.

To resume a lesson across chats, choose Brain > Save checkpoint, enter a topic and review the text before saving. Put your next step first. Reuse the same topic name to update it. In a new chat ask "Resume my PostgreSQL lesson". Use Forget to remove the checkpoint from memory. No chat is automatically converted into permanent profile data.

## Mira V8 • Offline vision

Start Behen AI.cmd opens the current app. Use Vision beside My files to open a picture, paste a copied image or capture the primary screen. Check the preview, enter your question and choose Ask offline. Crop sensitive areas before sharing. Only text questions and answers enter chat history. The last image is held in memory for Vision > Ask about last image. Clear it in Vision or switch chats. Each visual request includes that image and the new question, so repeat relevant details in follow-ups.

Quality uses OpenVINO/Qwen3-VL-2B-Instruct-int4-ov in vision8q. Light uses OpenVINO/InternVL2-1B-int4-ov in vision8i. Keep both local folders when moving the project. Model files are excluded from Git. Inference uses Intel GPU with CPU fallback on load failure. Screenshot mode runs a sharpening convolution on Intel NPU with CPU fallback and adds Windows OCR text when available. It does not run the whole language model on the NPU. Use clear close-up crops for small print. Vision results can be incorrect, especially numbers, counts, code and diagrams. The model unloads after about two idle minutes.

Local benchmark commands
- python -X utf8 bench8.py vision8q GPU
- python -X utf8 bench8.py vision8i GPU

## Mira 8.1 • Hardware and lessons

Click Usage for a rolling one-minute chart. Windows PDH reports system CPU usage and the busiest GPU and NPU engines. On this laptop Intel AI Boost was identified by running Whisper in isolation and matching the process adapter. The panel infers the NPU as the sole remaining non-display adapter. Missing counters display a dash. Values include other processes.

Whisper uses NPU encoding and CPU decoding. Unclear speech can trigger a second NPU pass. Supertonic uses a background GPU warm-up for short vocoder inputs and checks similarity with the CPU output. Longer inputs stay on CPU. Vision remains on Arc with optional NPU sharpening. A faster individual stage does not guarantee faster overall replies.

In DSA try “lets start with day 1”, “samajh nehi aaya”, Quiz me, Hint and Solution. The built-in starter lesson covers variables and loops. Day 2–4 use the matching course files when available. For other lessons ask “Explain binary search with a small example”. The local model can still make mistakes.
