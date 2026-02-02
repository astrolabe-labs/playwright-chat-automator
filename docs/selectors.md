# Selector Reference

CSS selectors used to interact with chat interfaces. Update these when UIs change.

## Claude.ai

```python
SELECTORS = {
    "input": '[contenteditable="true"], textarea[placeholder*="message"], div[data-placeholder], div.ProseMirror',
    "send_button": 'button[aria-label*="Send"], button[type="submit"]',
    "response": '[data-message-author="assistant"], .font-claude-message, div[class*="response"]',
}
```

### Input Field

Claude uses a ProseMirror-based rich text editor. The selector targets:

- `[contenteditable="true"]` — The editable div
- `div.ProseMirror` — ProseMirror's container class
- Fallbacks for textarea variants

### Send Button

- `button[aria-label*="Send"]` — Button with "Send" in aria-label
- `button[type="submit"]` — Generic submit fallback

Note: Pressing Enter usually sends the message. The send button click is a fallback.

### Response Container

- `[data-message-author="assistant"]` — Data attribute marking assistant messages
- `.font-claude-message` — Claude's message styling class
- `div[class*="response"]` — Generic fallback

The selector targets the **last** matching element to get the most recent response.

## Updating Selectors

When selectors break:

1. Open the chat interface in Chrome
2. Right-click on the element → Inspect
3. Find a stable attribute (prefer `data-*`, `aria-*`, or semantic HTML)
4. Test in browser console: `document.querySelector('your-selector')`
5. Update the `PLATFORM_SELECTORS` dict in `__init__.py`

### What Makes a Good Selector

**Stable:**
- `[data-testid="message-input"]`
- `[aria-label="Send message"]`
- `[role="textbox"]`

**Unstable (avoid):**
- `.css-1a2b3c4` — Generated class names change
- `div > div > div > span` — Structure changes break this
- `:nth-child(3)` — Position-dependent

## Debugging

Run with `--verbose` to see selector activity in logs.

If "Input field not found" appears:
1. Open the URL manually in Chrome
2. Verify you can see the chat input
3. Check if the page requires scrolling or clicking to reveal input
4. Inspect the input element and compare to current selectors

## Community Selectors

Submit working selectors for other platforms via PR. Include:

- Platform name and URL
- All three selectors (input, send, response)
- Date tested
- Any quirks or notes
