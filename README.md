# Smart Voice-Controlled AI Assistant

A Python desktop assistant for voice commands, laptop automation, browser actions, memory, AI chat, and web research.

## What It Can Do

- Listen to microphone commands when optional speech packages are installed.
- Speak responses with local text-to-speech when available.
- Detect intents such as opening apps, searching the web, creating folders, screenshots, memory, and Q&A.
- Open common Windows apps and websites.
- Store personal preferences in SQLite.
- Ask for confirmation before risky commands such as shutdown, restart, sleep, lock, file delete, and close app.
- Run from either a CLI loop or a small Tkinter dashboard.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m ai_assistant.cli
```

For the GUI:

```powershell
python -m ai_assistant.gui
```

For the React frontend:

```powershell
.\start_frontend.ps1
```

It starts a local server and opens `http://127.0.0.1:8765`.

If you have not installed the project as a package yet, run from this folder instead:

```powershell
python run_gui.py
```

Or use the PowerShell launcher that reads `.env`:

```powershell
.\start_gui.ps1
```

CLI without package installation:

```powershell
python run_cli.py
```

CLI with `.env`:

```powershell
.\start_cli.ps1
```

React frontend with `.env`:

```powershell
.\start_frontend.ps1
```

## Optional API Keys

AI answers work best with an OpenAI API key:

```powershell
$env:OPENAI_API_KEY="your-key"
```

Gemini is also supported:

```powershell
$env:GEMINI_API_KEY="your-gemini-key"
$env:GEMINI_MODEL="gemini-3.5-flash"
```

If `OPENAI_API_KEY` does not look like an OpenAI key, the app treats it as a Gemini key candidate for compatibility with older `.env` files.

To test the detected provider:

```powershell
python check_ai_key.py
```

Without an API key, the assistant still handles automation, browser search, memory, and basic fallback answers.

## Voice Support

Voice input and output are optional because PyAudio can require system-specific setup on Windows.

```powershell
pip install SpeechRecognition pyttsx3
```

If microphone support is unavailable, use the CLI or GUI text box.

The React frontend also supports browser speech recognition in Chrome or Edge:

- Click `Mic` to capture one command.
- Turn `Wake On` and say `hey assistant` or `hey assistant open chrome`.
- Use the robot face gestures: swipe up for screenshot, left for Chrome, right for AI news, and double-click to listen.
- Keep the page open while wake mode is enabled because browsers do not allow a closed page to keep listening.

## Example Commands

- `open chrome`
- `open vscode`
- `search latest AI news`
- `research MERN interview questions`
- `what is retrieval augmented generation`
- `create a folder named Projects`
- `remember my favorite IDE is VS Code`
- `what is my favorite IDE`
- `take a screenshot`
- `shutdown laptop`

## Project Layout

```text
src/ai_assistant/
  app.py              Orchestrates command handling
  cli.py              Command-line interface
  gui.py              Tkinter dashboard
  web_server.py       Local API and static server for React frontend
  intent.py           Rule-based intent detection
  safety.py           Confirmation policy
  memory.py           SQLite memory store
  speech.py           Optional speech-to-text
  tts.py              Optional text-to-speech
  automation.py       Laptop/system automation
  browser.py          Website and search actions
  ai.py               OpenAI/fallback answers
  research.py         Web research helper
frontend/
  index.html          React entry page
  app.js              React dashboard
  styles.css          Frontend styling
tests/
  test_intent.py
  test_memory.py
```

## Packaging

After installing dependencies:

```powershell
pyinstaller --name VoiceAssistant --onefile --windowed src\ai_assistant\gui.py
```
