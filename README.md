# Playwright Chat Automator

Browser automation for chat interfaces protected by Cloudflare.

## The Problem

Modern chat interfaces use Cloudflare bot detection. Standard automation tools get blocked. Your scripts fail with 403s or endless verification loops.

## The Solution

Inherit a human-verified browser session. Playwright uses a pre-authenticated Chrome profile where you've already passed Cloudflare's checks. The browser keeps those session cookies, and your automation runs as "you."

This isn't defeating Cloudflare—it's borrowing your own verified session.

## Installation

```bash
pip install playwright-chat-automator
```

Or from source:

```bash
git clone https://github.com/astrolabe-labs/playwright-chat-automator.git
cd playwright-chat-automator
pip install -e .
```

Then install browser dependencies:

```bash
playwright install chromium
```

## Quick Start

### 1. Set Up Your Browser Profile

First, create a Chrome profile that's logged into your target chat interface:

```bash
# Create profile directory
mkdir -p profiles/my-chat

# Open Chrome with this profile
google-chrome --user-data-dir=./profiles/my-chat
```

In that browser window:
1. Navigate to your chat interface (e.g., claude.ai)
2. Log in
3. Complete any Cloudflare verification
4. Close the browser

Your session is now saved in `profiles/my-chat`.

### 2. Configure Your Threads

Create `config/threads.json`:

```json
[
    {
        "name": "assistant-1",
        "url": "https://claude.ai/chat/abc123-def456",
        "message": "Good morning. Status update please."
    },
    {
        "name": "assistant-2", 
        "url": "https://claude.ai/chat/xyz789-abc123",
        "message": "Ready for today's tasks?"
    }
]
```

### 3. Run

```bash
python -m playwright_chat_automator --profile ./profiles/my-chat
```

Or via Python:

```python
from playwright_chat_automator import ChatAutomator

automator = ChatAutomator(profile_path="./profiles/my-chat")
automator.run("config/threads.json")
```

## Usage

### Command Line

```bash
# Basic run
python -m playwright_chat_automator --profile ./profiles/my-chat

# Custom config file
python -m playwright_chat_automator --profile ./profiles/my-chat --config my-threads.json

# Headless mode (no visible browser)
python -m playwright_chat_automator --profile ./profiles/my-chat --headless

# Custom delays between threads
python -m playwright_chat_automator --profile ./profiles/my-chat --delay 60

# Verbose logging
python -m playwright_chat_automator --profile ./profiles/my-chat --verbose
```

### Python API

```python
from playwright_chat_automator import ChatAutomator, Thread

# Using config file
automator = ChatAutomator(profile_path="./profiles/my-chat")
results = automator.run("config/threads.json")

# Programmatic threads
threads = [
    Thread(
        name="research-assistant",
        url="https://claude.ai/chat/abc123",
        message="Continue analysis from yesterday."
    ),
    Thread(
        name="writing-assistant",
        url="https://claude.ai/chat/def456",
        message="Draft ready for review?"
    )
]

automator = ChatAutomator(
    profile_path="./profiles/my-chat",
    headless=True,
    response_timeout=120,
    inter_thread_delay=30
)

results = automator.run_threads(threads)

for name, result in results.items():
    print(f"{name}: {'✓' if result.success else '✗'}")
    if result.response:
        print(f"  Response: {result.response[:200]}...")
```

### Custom Message Templates

```python
from playwright_chat_automator import ChatAutomator, MessageTemplate

# Define reusable templates
morning_check = MessageTemplate(
    "Good morning, {name}. Please provide:\n"
    "1. Current status\n"
    "2. Blockers (if any)\n"
    "3. Today's priorities"
)

automator = ChatAutomator(profile_path="./profiles/my-chat")
automator.set_default_template(morning_check)
automator.run("config/threads.json")  # Uses template for threads without custom messages
```

## Configuration

### threads.json

```json
[
    {
        "name": "assistant-name",
        "url": "https://chat-interface.com/thread/id",
        "message": "Optional custom message",
        "timeout": 180,
        "tags": ["research", "priority"]
    }
]
```

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Identifier for logging |
| `url` | Yes | Full URL to the chat thread |
| `message` | No | Custom wake message (uses default if omitted) |
| `timeout` | No | Response timeout in seconds (default: 120) |
| `tags` | No | Labels for filtering/grouping |

### Environment Variables

```bash
CHAT_AUTOMATOR_PROFILE=./profiles/default    # Default profile path
CHAT_AUTOMATOR_TIMEOUT=120                   # Response timeout (seconds)
CHAT_AUTOMATOR_DELAY=30                      # Delay between threads (seconds)
CHAT_AUTOMATOR_HEADLESS=false                # Run headless
CHAT_AUTOMATOR_LOG_DIR=./logs                # Log directory
```

## How It Works

```
+-------------------------------------------------------------+
|                    YOUR BROWSER SESSION                      |
|  (Logged in, Cloudflare-verified, cookies intact)           |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                 PLAYWRIGHT PERSISTENT CONTEXT                |
|  launch_persistent_context(profile_path)                    |
|  - Inherits cookies                                         |
|  - Inherits localStorage                                    |
|  - Inherits session state                                   |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
|                    AUTOMATION RUNS                          |
|  For each thread:                                           |
|    1. Navigate to URL                                       |
|    2. Find input field                                      |
|    3. Type message                                          |
|    4. Send                                                  |
|    5. Wait for response                                     |
|    6. Capture response                                      |
|    7. Log results                                           |
+-------------------------------------------------------------+
```

The key insight: Playwright's `launch_persistent_context()` uses an existing browser profile directory. If that profile has valid session cookies, Cloudflare sees a returning verified user—not a bot.

## Supported Platforms

Tested primarily with **claude.ai**. The technique works with any Cloudflare-protected chat interface, but selectors may need adjustment.

Community contributions for other platforms welcome. See [docs/adding-platforms.md](docs/adding-platforms.md).

## Scheduling

### Linux (cron)

```bash
# Wake threads at 6 AM daily
0 6 * * * cd /path/to/project && python -m playwright_chat_automator --profile ./profiles/my-chat --headless >> logs/cron.log 2>&1
```

### Windows (Task Scheduler)

1. Open Task Scheduler
2. Create Basic Task → "Chat Automator"
3. Trigger: Daily at preferred time
4. Action: Start a program
   - Program: `python`
   - Arguments: `-m playwright_chat_automator --profile C:\path\to\profiles\my-chat --headless`
   - Start in: `C:\path\to\project`

### macOS (launchd)

See [docs/scheduling.md](docs/scheduling.md) for launchd plist example.

## Logging

Each run creates: `logs/run_YYYYMMDD_HHMMSS.log`

Contains:
- Threads visited
- Messages sent
- Responses captured (truncated)
- Errors and timing

```python
# Custom log directory
automator = ChatAutomator(
    profile_path="./profiles/my-chat",
    log_dir="./my-logs"
)
```

## Troubleshooting

### "Cloudflare verification loop"

Your session expired. Re-authenticate:
1. Open Chrome with your profile: `google-chrome --user-data-dir=./profiles/my-chat`
2. Navigate to the chat interface
3. Complete verification
4. Close browser
5. Run automator again

### "Input field not found"

The chat interface UI changed. Check selectors in the platform config. See [docs/selectors.md](docs/selectors.md).

### "Response timeout"

The chat service is slow or the response is very long. Increase timeout:

```bash
python -m playwright_chat_automator --profile ./profiles/my-chat --timeout 300
```

### "Browser closes immediately"

Run with `--verbose` to see errors. Check that your profile path exists and contains valid Chrome data.

## Limitations

- **Session maintenance**: Browser sessions expire. Plan for periodic manual re-authentication.
- **UI changes**: Chat interfaces update their DOM. Selectors may break.
- **Rate limits**: Sending too fast may trigger rate limiting. Use appropriate delays.
- **Single browser**: One automation run = one browser. Don't run parallel instances on the same profile.

## Why Not Just Use the API?

If the chat interface offers an API, use it. APIs are more reliable and don't require browser automation.

This tool exists for interfaces that:
- Don't offer public APIs
- Have API limitations you need to work around
- Require browser-based sessions for full functionality (like native memory/context)

## Contributing

Contributions welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Especially welcome:
- Platform configs for other chat interfaces
- Selector updates when UIs change
- Documentation improvements

## License

MIT License. See [LICENSE](LICENSE) for details.

---

Built by [Astrolabe Labs](https://github.com/astrolabe-labs)
