# Mira 4 • Offline desktop assistant
Open Start Behen AI.cmd. Use New chat for laptop commands, Study Room for lessons and English practice for conversation. Talk starts the mic. Wake standby is optional and only works while Mira is running.

## System Doctor
Choose System Doctor for an overview or type “My laptop is slow”, “WiFi nahi chal raha”, “PostgreSQL not starting”, “My C drive is full” or “check battery health” in New chat. Scans use read-only Windows queries. No external connectivity tests. An active adapter does not guarantee internet access.

A stopped supported service can be intentional. Review the reason before approving a start. Supported services are Windows Audio, WLAN AutoConfig, Print Spooler and PostgreSQL 19. Disabled services stay disabled. A DNS complaint can offer a cache flush. No repair runs without a separate click on Review and a Yes confirmation. Windows may deny a request. Mira does not silently elevate, delete files, close processes, edit the registry, install drivers or execute model-generated shell commands.

## Code and learning
Code workspace opens a local text file in a draft. Check Python syntax parses without running. Review selection sends up to 2,050 characters to the local tutor and stores the selection in the chat. Save a copy creates a new text file in Exports after approval. The original file stays intact.

Use Instructions for preferences such as “Answer in English. Explain one concept at a time and show a C++ example.” Use Style inside a lesson for study preferences. The model can make mistakes. Your conversation history and preferences are stored locally, not used for training.

## Privacy
Local Qwen uses loopback only. Speech and screen OCR run locally. No cloud key or paid API is needed. Chats, notes, tasks, reminder state and preferences are saved as part of normal app use. App launches, requested changes to tasks or notes, chat exports and repair commands prompt for approval. Read screen requires confirmation and review. Keep only one Mira version open to avoid conflicting reminder updates.

The older Start Mira V3.cmd is a fallback interface with the earlier approval behaviour. Use V4 for permission checks.
