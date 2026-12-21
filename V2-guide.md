# Mira 2.0

Double-click **Start Behen AI.cmd**. The microphone stays off until you press **Talk**. Pick your microphone in the lower right. The laptop Microphone Array is preferred. Keep the old **Start Mira Classic.cmd** for the original interface.

## A 10-minute English session

1. Select **English practice**, then **Talk**. Wait for **Listening**. The first turn loads speech recognition.
2. Describe your day in a few sentences. Pause for about 1.3 seconds for Mira to respond. Each turn can last about 25 seconds.
3. Try "Please act as an interviewer for a junior developer role." Answer the follow-up. Repeat a corrected sentence aloud.
4. Say "End call" or press Esc. Read the highlighted corrections. Use Replay to hear the last reply. Export creates a UTF-8 text file under Exports.
5. Next time, reopen that same English chat. Press Talk and ask "Can we continue our interview?"

Talk is a turn-based call. Wait until Mira finishes speaking before you reply. During a call, Mute mic pauses input and Stop or Esc ends the call. Typed chat uses the Voice checkbox. In chat mode, type help for commands. In English practice, task-like sentences go to the tutor instead of launching apps.

## Assistant examples

- system status
- check RAM then check battery
- add task practise SQL then show tasks
- complete task 1
- remind me in 10 minutes to stretch
- remember I prefer short answers
- open calculator then open notepad

Use up to five supported commands joined by "then". This is a limited local command set. It does not take control of arbitrary windows. For **Read screen**, put the content on the primary display behind Mira, hide private items, and confirm. Review or edit the English OCR text before requesting an explanation. The image is processed in memory. Extracted text is limited to the first 1,800 characters and saved in the chat only after you send it.

## Privacy and memory

Recent chats and tasks are stored locally as plain text in conversations.sqlite3. Search by title or message. Delete removes a selected conversation after confirmation. Exports, tasks, saved notes and reminders are separate. Tasks are shared across chats. Settings, the assistant name, explicit notes and reminders use settings.json. Keep Mira open for timely reminders. Do not run Classic and V2 together for reminders.

Saved conversations reopen after restart. The model receives a bounded selection of recent and relevant older messages. It cannot reliably recall every detail in a very long chat. Previous Classic conversations were held in memory only. No microphone recording is saved. Recognition and tutor corrections can be wrong.

## Learning path

- Python functions, exceptions and classes. Start with workspace_v2.py and add one read-only command.
- SQLite and SQL. Trace Store.add and Store.context, then run python test_v2.py.
- Tkinter, threads and queues. Follow call, listen and tick in mira_v2.py. Run python mira_v2.py --test-call for a simulated call with no mic capture.
- Local model APIs and prompting. Inspect brain.py and compare responses with and without recent messages.
- Audio and speech. Study RMS, silence detection, Whisper, OpenVINO and Kokoro in speech.py and speaker.py.
- Desktop automation. Learn OCR and Windows UI Automation, action allowlists and confirmation before sensitive actions.

## 2.1 • English and wake standby
The microphone starts in English. Choose Hinglish for mixed speech. English practice always listens in English. Review speech lets you edit each transcript before it is saved or acted on. Lower confidence readings prompt for review automatically.

Choose Wake standby and confirm to minimize and listen locally. Allow a few seconds for the first model load. Say "Hey Meera" on its own, pause and wait for the window to reopen and show Listening. Then say "Check RAM then check battery". Standby uses the local speech recognizer, consumes power and may respond to nearby voices. The wake phrase opens an assistant call and does not execute a command by itself. Restore the window manually to cancel standby. End call or Esc stops listening. Closing Mira stops wake detection. There is no Windows startup service.

## 2.2 • Speech detection
The local Silero ONNX speech detector runs before Whisper. Isolated thanks and common video sign-offs are held back in automatic mode. If you genuinely want to say “thank you”, enable Review speech and repeat it. The app does not save rejected clips. English replies use Kokoro Heart and Bella. Run python test_gate.py to check synthetic noise, hum, silence and sample speech.
