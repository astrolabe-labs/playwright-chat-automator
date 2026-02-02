# Adding Platform Support

This guide explains how to add support for new chat interfaces.

## What You Need

Each platform requires CSS selectors for:

1. **Input field** — Where messages are typed
2. **Send button** — To submit the message (if Enter doesn't work)
3. **Response container** — Where assistant responses appear

## Finding Selectors

1. Open the chat interface in Chrome
2. Right-click on the input field → Inspect
3. Find a stable selector (avoid dynamic classes like `css-1a2b3c`)
4. Prefer:
   - `[contenteditable="true"]` for rich text inputs
   - `[data-*]` attributes (often stable)
   - `[aria-label]` attributes
   - Semantic roles

Repeat for send button and response container.

## Adding to the Code

Edit `playwright_chat_automator/__init__.py`:

```python
PLATFORM_SELECTORS = {
    "claude.ai": {
        "input": '[contenteditable="true"], textarea[placeholder*="message"]',
        "send_button": 'button[aria-label*="Send"]',
        "response": '[data-message-author="assistant"]',
    },
    
    # Add your platform here
    "newplatform.com": {
        "input": 'YOUR_INPUT_SELECTOR',
        "send_button": 'YOUR_SEND_SELECTOR',
        "response": 'YOUR_RESPONSE_SELECTOR',
    },
    
    "default": {
        # Fallback selectors
    }
}

def get_selectors(url: str) -> dict:
    if "claude.ai" in url:
        return PLATFORM_SELECTORS["claude.ai"]
    if "newplatform.com" in url:
        return PLATFORM_SELECTORS["newplatform.com"]
    return PLATFORM_SELECTORS["default"]
```

## Testing

1. Create a test thread config for the new platform
2. Run with `--verbose` to see what's happening
3. Check logs for selector failures
4. Iterate on selectors until stable

## Submitting a PR

Include:

1. The selectors you found
2. Platform name and URL pattern
3. Any special notes (e.g., "requires clicking send button, Enter doesn't work")
4. Confirmation that you tested it

## Platform-Specific Notes

### Interfaces Using ProseMirror

Many modern chat interfaces use ProseMirror for rich text. Look for:

```
div.ProseMirror[contenteditable="true"]
```

### Interfaces with Shadow DOM

Some interfaces use Shadow DOM. Playwright handles this, but selectors need adjustment:

```python
# Access shadow root
shadow_host = await page.query_selector('chat-input')
shadow_root = await shadow_host.evaluate_handle('el => el.shadowRoot')
input_field = await shadow_root.query_selector('textarea')
```

### Interfaces with iframes

If the chat is in an iframe:

```python
frame = page.frame(name="chat-frame")  # or by URL
input_field = await frame.wait_for_selector('textarea')
```

## Selector Stability

Chat interfaces update frequently. Selectors break.

**Most stable** (prefer these):
- `[aria-label="..."]`
- `[data-testid="..."]`
- `[role="textbox"]`
- Semantic HTML (`textarea`, `button[type="submit"]`)

**Least stable** (avoid):
- Generated class names (`class="css-1a2b3c"`)
- Deep nesting (`div > div > div > span`)
- Position-based (`:nth-child(3)`)

## Community Platforms

Platforms with confirmed working selectors:

| Platform | Status | Notes |
|----------|--------|-------|
| claude.ai | ✓ | Primary tested platform |

Submit a PR to add your platform to this list.
