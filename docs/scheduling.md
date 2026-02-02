# Scheduling Automation Runs

## Linux (cron)

```bash
# Edit crontab
crontab -e

# Add entry for 6 AM daily
0 6 * * * cd /path/to/playwright-chat-automator && python -m playwright_chat_automator --profile ./profiles/my-chat --headless >> logs/cron.log 2>&1
```

### Tips

- Use full paths to avoid `$PATH` issues
- `--headless` required for cron (no display)
- Redirect output for debugging
- Consider running from a virtual environment:
  ```bash
  0 6 * * * cd /path/to/project && /path/to/venv/bin/python -m playwright_chat_automator ...
  ```

## Windows (Task Scheduler)

1. Open Task Scheduler (search in Start menu)
2. Click **Create Basic Task**
3. Configure:
   - **Name**: "Chat Automator"
   - **Trigger**: Daily at your preferred time
   - **Action**: Start a program
     - **Program**: `python` (or full path to python.exe)
     - **Arguments**: `-m playwright_chat_automator --profile C:\path\to\profiles\my-chat --headless`
     - **Start in**: `C:\path\to\playwright-chat-automator`

### Tips

- Use "Run whether user is logged on or not" for reliability
- Set "Run with highest privileges" if needed
- Configure to start if missed

## macOS (launchd)

Create `~/Library/LaunchAgents/com.astrolabe.chat-automator.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.astrolabe.chat-automator</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/usr/local/bin/python3</string>
        <string>-m</string>
        <string>playwright_chat_automator</string>
        <string>--profile</string>
        <string>/Users/you/chat-automator/profiles/my-chat</string>
        <string>--headless</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>/Users/you/chat-automator</string>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>6</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    
    <key>StandardOutPath</key>
    <string>/Users/you/chat-automator/logs/launchd.log</string>
    
    <key>StandardErrorPath</key>
    <string>/Users/you/chat-automator/logs/launchd-error.log</string>
</dict>
</plist>
```

Load it:

```bash
launchctl load ~/Library/LaunchAgents/com.astrolabe.chat-automator.plist
```

Unload to stop:

```bash
launchctl unload ~/Library/LaunchAgents/com.astrolabe.chat-automator.plist
```

### Tips

- Use full paths for everything
- Test manually first before scheduling
- Check logs if it doesn't run

## Docker (Optional)

For containerized scheduling, you'll need to:

1. Mount your profile directory
2. Use a VNC or Xvfb for headless operation
3. Handle browser installation in the container

This is more complex — recommended only if you need container isolation.

## Session Expiration

Sessions expire. Plan for maintenance:

- **Daily runs**: Sessions usually last 24+ hours, should be fine
- **Infrequent runs**: Check and refresh sessions before scheduled runs
- **Monitoring**: Add alerting if automation fails (exit code != 0)

Consider a weekly calendar reminder to verify sessions are still valid.
