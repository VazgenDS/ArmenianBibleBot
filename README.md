# Armenian Bible Bot

Telegram bot for reading and searching the Armenian Bible.

## Features

- Direct verse lookup, e.g. `Հովհաննես 3:16`
- Verse ranges, e.g. `Հովհաննես 3:16-18`
- Full chapter view
- Smart word search with Armenian lemmatization and spelling normalization
- SQLite FTS5 search index
- Previous / next verse navigation
- Favorites
- Personal notes
- Verse sharing
- Daily verse
- Daily verse subscription with a custom time
- Reading plans
- Plan pause / resume / restart
- Plan history and progress
- Per-plan reminders
- Reading streaks and streak milestones

## Requirements

- Python 3.11 recommended
- Telegram bot token from BotFather
- `data/bible.db` containing the Bible text

## Quick start on Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and set your real bot token:

```env
BOT_TOKEN=your_real_bot_token
DATABASE_PATH=data/bible.db
```

Then run:

```powershell
python app.py
```

You can also run `python main.py`; it is only a compatibility entry point that starts the same application.

## Telegram commands

| Command | Purpose |
|---|---|
| `/start` | Open the main menu |
| `/search` | Search the Bible |
| `/favorites` | Open saved verses |
| `/notes` | Open personal notes |
| `/daily` | Show today's verse |
| `/daily_on` | Enable the daily verse subscription |
| `/daily_off` | Disable the daily verse subscription |
| `/daily_time HH:MM` | Change the daily verse time |
| `/plans` | Open reading plans |

## Project structure

```text
BibleBot/
├── app.py                         # Main application entry point
├── config.py                      # Environment/config loading
├── bot/
│   ├── handlers/                  # Telegram commands and callbacks
│   ├── keyboards/                 # Inline keyboards
│   └── states.py                  # FSM states
├── services/                      # Bible/search/scheduler business logic
├── database/                      # SQLite repository layer
├── crawler/                       # Bible import/discovery utilities
├── data/
│   └── bible.db                   # Local Bible + user-state database
├── requirements.txt
└── .env.example
```

## Database note

`data/bible.db` contains the Bible text and can also contain user-specific bot data such as favorites, notes, subscriptions, reading-plan progress, and streaks. For that reason it is ignored by Git and should not be published to a public repository if it has been used by real users.

The release ZIP may contain the current database so the bot can run immediately. Keep that ZIP private if the database contains real user data.

## Rebuilding the Bible data

The `crawler/` folder contains utilities used to discover/import Bible content. These scripts depend on `requests` and `beautifulsoup4`, which are included in `requirements.txt`.

## Time zone

Daily verses and plan reminders use `Asia/Yerevan`.

## Security

- Never commit `.env`.
- Never print or log `BOT_TOKEN`.
- If a token is exposed publicly, revoke/regenerate it with BotFather.
- Do not publish a used `bible.db` if it contains Telegram user IDs, notes, favorites, or progress.
