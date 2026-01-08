# DayZ Discord Auto-Whitelist Bot

A simple Discord bot that watches a specific Discord channel for *approved application* messages (e.g. “submission has been accepted”), extracts the applicant’s **Steam64 ID** and **Username**, and appends them to your DayZ server `whitelist.txt`.

> **Important:** This repo does **not** include any Discord bot token/keys. Keep your token private and never commit it to GitHub.

---

## What it does

When a message appears in your configured channel that contains **“submission has been accepted”**, the bot:

- Extracts the first Steam64 ID matching `7656xxxxxxxxxxxxx` (17 digits starting with `7656`)
- Extracts `Username: <name>` if present
- Appends a line to your whitelist file:

```
7656119XXXXXXXXXX //SomeUsername
```

- Reacts ✅ on success, ⚠️ if already whitelisted, ❌ if it can’t parse the Steam64 ID.

---

## Requirements

- Python **3.10+** recommended
- A Discord bot created in the Discord Developer Portal
- `Message Content Intent` enabled for the bot (see below)

---

## 1) Create the bot in Discord Developer Portal

1. Create an application and add a **Bot**
2. Copy your **Bot Token** (keep it secret)
3. Go to **Bot → Privileged Gateway Intents**
   - ✅ Enable **Message Content Intent**

---

## 2) Invite the bot to your Discord server

Use the OAuth2 URL Generator:

- Scope: `bot`
- Permissions (minimum recommended):
  - View Channels / Read Messages
  - Read Message History
  - Add Reactions
  - Send Messages

---

## 3) Install dependencies

In the bot folder:

```bash
pip install -r requirements.txt
```

---

## 4) Configure

### Option A (recommended): Environment variables

Set these:

- `DISCORD_BOT_TOKEN` – your Discord bot token
- `CHANNEL_ID_TO_WATCH` – the channel ID where approvals are posted (numbers only)
- `WHITELIST_FILE_PATH` – full path to your `whitelist.txt`

**Windows PowerShell**
```powershell
$env:DISCORD_BOT_TOKEN="YOUR_TOKEN"
$env:CHANNEL_ID_TO_WATCH="123456789012345678"
$env:WHITELIST_FILE_PATH="C:\DayZServer\whitelist.txt"
python ".\Whitelist Bot.py"
```

**Windows CMD**
```cmd
set DISCORD_BOT_TOKEN=YOUR_TOKEN
set CHANNEL_ID_TO_WATCH=123456789012345678
set WHITELIST_FILE_PATH=C:\DayZServer\whitelist.txt
python "Whitelist Bot.py"
```

### Option B: Config file

1. Copy `config.example.py` → `config.py`
2. Edit the values inside `config.py`
3. Adjust the bot to import from `config.py` (see “Suggested refactor” below)

---

## 5) Run it

### Your way: `.bat` launcher (Windows)

Use `run_bot_example.bat` (rename if you want):

```bat
@echo off
cd /d "%~dp0"
python "Whitelist Bot.py"
pause
```

### Other ways to run it

- **Task Scheduler (Windows):** run on startup/logon, auto-restart
- **systemd (Linux):** service with restart-on-failure
- **Docker:** containerized deployment
- **tmux/screen (Linux):** keep it running in a session

---

## Troubleshooting

### Bot is online but not reacting
- Confirm **Message Content Intent** is enabled in the Developer Portal
- Confirm you set the correct `CHANNEL_ID_TO_WATCH`
- Confirm the approval message contains “submission has been accepted”

### “Whitelist file not found!”
- Check `WHITELIST_FILE_PATH` is correct
- Ensure the account running the bot has write permission

### Steam64 not detected
- The bot matches Steam64 IDs starting with `7656` and exactly 17 digits

---

## Security notes

- **Never** commit your bot token.
- Prefer environment variables or a local `config.py` that is excluded by `.gitignore`.

---

## License

MIT (see `LICENSE`).
