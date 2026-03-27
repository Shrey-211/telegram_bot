# OpenCode Telegram Bot

A Telegram bot that acts as a bridge between **Telegram** and **[OpenCode](https://opencode.ai)**. You send a message on Telegram, the bot forwards it to OpenCode's local API, and the AI response is sent back to you — all from your phone.

---

## How It Works (Big Picture)

```
You (Telegram) ──message──▸ Bot ──HTTP POST──▸ OpenCode (localhost:4096)
                                                       │
You (Telegram) ◂──reply──── Bot ◂──response───────────┘
```

1. You type a message to the bot on Telegram.
2. The bot receives it via Telegram's polling API.
3. It forwards the text to the OpenCode server running on your machine.
4. OpenCode processes the prompt and returns a response.
5. The bot sends that response back to you on Telegram.

---

## Prerequisites

Before you begin, make sure you have the following installed on your computer:

| Requirement | Minimum Version | How to Check |
|---|---|---|
| **Python** | 3.10+ | `python --version` |
| **pip** | (comes with Python) | `pip --version` |
| **OpenCode** | Latest | `opencode --version` |

> **Don't have Python?** Download it from [python.org](https://www.python.org/downloads/). During installation on Windows, make sure to check **"Add Python to PATH"**.

---

## Step-by-Step Setup

### 1. Clone or Download This Project

If you downloaded a ZIP, extract it. Then open a terminal and navigate into the project folder:

```bash
cd path/to/this/folder
```

### 2. Create a Virtual Environment

A virtual environment keeps this project's dependencies isolated from your system Python.

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

After activation you should see `(venv)` at the beginning of your terminal prompt. This means the virtual environment is active.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **python-telegram-bot** — the library that talks to the Telegram API.
- **aiohttp** — an async HTTP client used to communicate with OpenCode's local server.

### 4. Create a Telegram Bot (Get Your Bot Token)

1. Open Telegram and search for **@BotFather**.
2. Send `/newbot` and follow the prompts to choose a name and username.
3. BotFather will give you a **token** that looks like `123456789:ABCDefGhIJKlmNoPQRsTUVwxyz`.
4. Copy that token — you'll need it in the next step.

### 5. Configure the Bot

Open `telegram_bot_v0.py` in any text editor and update these lines near the top of the file:

```python
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"          # paste the token from BotFather
WORKSPACE_PATH = "D:/workspace/open_code"  # path to your OpenCode workspace
OPENCODE_BASE_URL = "http://localhost:4096" # leave as-is unless you changed the port
```

| Variable | What It Is |
|---|---|
| `BOT_TOKEN` | The token you got from BotFather |
| `WORKSPACE_PATH` | The folder OpenCode should use as its working directory |
| `OPENCODE_BASE_URL` | The URL where OpenCode's HTTP server is running |

### 6. Start OpenCode

In a **separate terminal**, start OpenCode in HTTP server mode:

```bash
opencode --http
```

By default it listens on `http://localhost:4096`. Keep this terminal open.

### 7. Run the Bot

Back in your project terminal (with the venv activated):

```bash
python telegram_bot_v0.py
```

You should see:

```
Bot v0 starting — polling...
```

The bot is now live. Open Telegram and start chatting with it.

---

## Bot Commands

| Command | What It Does |
|---|---|
| `/start` | Shows a welcome message |
| `/newchat` | Clears the current session so the next message starts a fresh conversation |
| *(any text)* | Forwards your message to OpenCode and returns the AI response |

---

## Project Structure

```
.
├── telegram_bot_v0.py   # The bot (single file, ~145 lines)
├── requirements.txt     # Python dependencies
├── venv/                # Virtual environment (created by you, not committed)
└── README.md            # You are here
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'telegram'"
You forgot to activate the virtual environment or install dependencies. Run:
```bash
# Activate venv first (see Step 2), then:
pip install -r requirements.txt
```

### "Cannot connect to host localhost:4096"
OpenCode's HTTP server isn't running. Open another terminal and run:
```bash
opencode --http
```

### "Failed to create OpenCode session"
Double-check that `WORKSPACE_PATH` in the script points to a valid directory on your machine.

### Bot doesn't respond on Telegram
- Make sure `BOT_TOKEN` is correct (no extra spaces or quotes around it).
- Make sure the bot is running (`python telegram_bot_v0.py` is active in a terminal).
- Try sending `/start` first.

### Response is cut off
Telegram limits messages to 4096 characters. Long responses are automatically truncated with a `[truncated]` marker.

---

## Deactivating the Virtual Environment

When you're done, you can deactivate the virtual environment by running:

```bash
deactivate
```

---

## License

This project is provided as-is for educational purposes.
