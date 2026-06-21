# Warden

![Build Status](https://github.com/najibchy/cli-ai-agent/actions/workflows/build-executables.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

A general-purpose AI agent you can run from your terminal — chat with it, hand it one-off tasks, and let it use tools (shell commands, file read/write, web fetching) to actually get things done, not just talk about them.

Named for its core safety feature: Warden watches over any action that could change your system, and asks for your confirmation before it acts.

Built on Google's free-tier Gemini API.

## Features

- **Interactive chat mode** — multi-turn conversation with full context memory
- **One-off task mode** — `warden run "task"` for quick automation without entering a session
- **Tool use** — can run shell commands, read/write files, and fetch web pages on its own
- **Safety gate** — any action that changes state (running a shell command, writing a file) requires your explicit `y/n` confirmation before it executes
- **Persistent history** — every conversation is saved to disk and can be resumed with `--resume`
- **Cross-platform** — adapts shell command syntax automatically for Windows, macOS, and Linux
- **Configurable** — model and settings stored in `~/.config/warden/`

## Installation

### Option 1: Prebuilt binary (no Python required)

Download the latest binary for your OS from the [Releases page](https://github.com/najibchy/cli-ai-agent/releases) — `warden-linux`, `warden-macos`, or `warden-windows.exe`. On Linux/macOS, make it executable first:

```bash
chmod +x warden-linux   # or warden-macos
./warden-linux chat
```

### Option 2: From source

```bash
git clone https://github.com/najibchy/cli-ai-agent.git
cd cli-ai-agent
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

### API Key

Get a free Gemini API key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey), then:

```bash
mkdir -p ~/.config/warden
echo "GEMINI_API_KEY=your_key_here" > ~/.config/warden/.env
```

Edit that file and replace `your_key_here` with your real key.

## Usage

```bash
# Start an interactive chat session
warden chat

# Resume your most recent conversation
warden chat --resume

# Run a single one-off task
warden run "Summarize the README.md in this directory"

# List past conversation sessions
warden history
```

## How tool calling & safety work

Warden has access to four tools: `run_shell_command`, `read_file`, `write_file`, and `fetch_url`. Read-only tools run automatically. Anything that changes your system (`run_shell_command`, `write_file`) pauses and shows you exactly what it wants to do — you approve or decline before it runs.

## Project structure

```
cli-ai-agent/
├── pyproject.toml
├── README.md
├── LICENSE
├── run_warden.py          # Entry point used for standalone binary builds
├── .github/workflows/      # CI: builds cross-platform executables on tagged releases
├── src/
│   └── warden_agent/
│       ├── __init__.py
│       ├── cli.py          # CLI commands (chat, run, history)
│       ├── agent.py        # Core agent loop, tool-calling, confirmation gate
│       ├── tools.py        # Tool implementations
│       ├── config.py       # Config file handling
│       └── storage.py      # Conversation history persistence
└── tests/
    ├── conftest.py
    ├── test_agent.py
    ├── test_config.py
    ├── test_storage.py
    └── test_tools.py
```

## Running tests

```bash
pip install -e ".[dev]"
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -v
```

## Tech stack

- Python 3.12
- [google-genai](https://github.com/googleapis/python-genai) — official Gemini API SDK
- [Typer](https://typer.tiangolo.com/) — CLI framework
- PyInstaller — standalone binary builds
- pytest — testing

## License

MIT — see [LICENSE](LICENSE)