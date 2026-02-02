"""
Playwright Chat Automator

Browser automation for chat interfaces protected by Cloudflare.
Uses persistent browser contexts to inherit human-verified sessions.
"""

import asyncio
import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

from playwright.async_api import async_playwright, Page, BrowserContext


# ============================================
# DATA CLASSES
# ============================================

@dataclass
class Thread:
    """Configuration for a single chat thread."""
    name: str
    url: str
    message: Optional[str] = None
    timeout: int = 120
    tags: list = field(default_factory=list)


@dataclass
class Result:
    """Result of visiting a thread."""
    success: bool
    response: Optional[str] = None
    error: Optional[str] = None
    duration: float = 0.0


class MessageTemplate:
    """Reusable message template with variable substitution."""
    
    def __init__(self, template: str):
        self.template = template
    
    def format(self, **kwargs) -> str:
        return self.template.format(**kwargs)


# ============================================
# PLATFORM SELECTORS
# ============================================

# Selectors for different chat platforms
# Community contributions welcome for additional platforms

PLATFORM_SELECTORS = {
    "claude.ai": {
        "input": '[contenteditable="true"], textarea[placeholder*="message"], div[data-placeholder], div.ProseMirror',
        "send_button": 'button[aria-label*="Send"], button[type="submit"]',
        "response": '[data-message-author="assistant"], .font-claude-message, div[class*="response"]',
    },
    "default": {
        "input": '[contenteditable="true"], textarea, input[type="text"]',
        "send_button": 'button[type="submit"], button[aria-label*="send" i]',
        "response": '[class*="assistant"], [class*="response"], [class*="message"]',
    }
}


def get_selectors(url: str) -> dict:
    """Get appropriate selectors based on URL."""
    if "claude.ai" in url:
        return PLATFORM_SELECTORS["claude.ai"]
    # Add more platform detection here
    return PLATFORM_SELECTORS["default"]


# ============================================
# CORE AUTOMATOR
# ============================================

class ChatAutomator:
    """
    Automates interactions with chat interfaces using persistent browser sessions.
    
    Args:
        profile_path: Path to Chrome user data directory with authenticated session
        headless: Run browser without visible window
        response_timeout: Seconds to wait for chat response
        inter_thread_delay: Seconds to wait between threads
        log_dir: Directory for log files
    """
    
    DEFAULT_MESSAGE = "Hello. Please confirm you're ready."
    
    def __init__(
        self,
        profile_path: str,
        headless: bool = False,
        response_timeout: int = 120,
        inter_thread_delay: int = 30,
        log_dir: str = "./logs"
    ):
        self.profile_path = Path(profile_path)
        self.headless = headless
        self.response_timeout = response_timeout
        self.inter_thread_delay = inter_thread_delay
        self.log_dir = Path(log_dir)
        self.default_template: Optional[MessageTemplate] = None
        
        # Validate profile exists
        if not self.profile_path.exists():
            raise FileNotFoundError(
                f"Profile path not found: {self.profile_path}\n"
                f"Create it with: google-chrome --user-data-dir={self.profile_path}"
            )
        
        # Ensure log directory exists
        self.log_dir.mkdir(parents=True, exist_ok=True)
    
    def set_default_template(self, template: MessageTemplate):
        """Set default message template for threads without custom messages."""
        self.default_template = template
    
    def run(self, config_path: str) -> dict[str, Result]:
        """
        Run automation from a config file.
        
        Args:
            config_path: Path to threads.json configuration
            
        Returns:
            Dictionary mapping thread names to Results
        """
        threads = self._load_config(config_path)
        return asyncio.run(self._run_async(threads))
    
    def run_threads(self, threads: list[Thread]) -> dict[str, Result]:
        """
        Run automation on a list of Thread objects.
        
        Args:
            threads: List of Thread configurations
            
        Returns:
            Dictionary mapping thread names to Results
        """
        return asyncio.run(self._run_async(threads))
    
    def _load_config(self, config_path: str) -> list[Thread]:
        """Load thread configuration from JSON file."""
        with open(config_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        threads = []
        for item in data:
            threads.append(Thread(
                name=item["name"],
                url=item["url"],
                message=item.get("message"),
                timeout=item.get("timeout", self.response_timeout),
                tags=item.get("tags", [])
            ))
        return threads
    
    async def _run_async(self, threads: list[Thread]) -> dict[str, Result]:
        """Async implementation of the automation run."""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = self.log_dir / f"run_{timestamp}.log"
        
        results = {}
        
        with open(log_path, 'w', encoding='utf-8') as log:
            log.write(f"CHAT AUTOMATOR RUN\n")
            log.write(f"Started: {datetime.now().isoformat()}\n")
            log.write(f"Profile: {self.profile_path}\n")
            log.write(f"Threads: {len(threads)}\n")
            log.write(f"{'='*60}\n\n")
            
            async with async_playwright() as p:
                # Launch with persistent context
                browser = await p.chromium.launch_persistent_context(
                    str(self.profile_path),
                    headless=self.headless,
                    channel="chrome",
                    args=[
                        "--disable-blink-features=AutomationControlled",
                        "--no-sandbox"
                    ]
                )
                
                page = await browser.new_page()
                
                for i, thread in enumerate(threads):
                    log.write(f"\n{'='*60}\n")
                    log.write(f"THREAD: {thread.name}\n")
                    log.write(f"URL: {thread.url}\n")
                    log.write(f"Time: {datetime.now().isoformat()}\n")
                    log.write(f"{'='*60}\n\n")
                    
                    result = await self._visit_thread(page, thread, log)
                    results[thread.name] = result
                    
                    # Delay between threads (except after last one)
                    if i < len(threads) - 1:
                        log.write(f"Waiting {self.inter_thread_delay}s before next thread...\n")
                        await asyncio.sleep(self.inter_thread_delay)
                
                await browser.close()
            
            # Summary
            log.write(f"\n{'='*60}\n")
            log.write("SUMMARY\n")
            log.write(f"{'='*60}\n")
            
            success_count = sum(1 for r in results.values() if r.success)
            log.write(f"Successful: {success_count}/{len(results)}\n\n")
            
            for name, result in results.items():
                status = "✓ SUCCESS" if result.success else "✗ FAILED"
                log.write(f"{name}: {status}\n")
                if result.error:
                    log.write(f"  Error: {result.error}\n")
            
            log.write(f"\nCompleted: {datetime.now().isoformat()}\n")
        
        return results
    
    async def _visit_thread(self, page: Page, thread: Thread, log) -> Result:
        """Visit a single thread, send message, capture response."""
        
        start_time = datetime.now()
        selectors = get_selectors(thread.url)
        
        try:
            # Navigate
            log.write("Navigating to thread...\n")
            await page.goto(thread.url, wait_until="networkidle", timeout=60000)
            await asyncio.sleep(3)  # Let page settle
            
            # Find input field
            log.write("Looking for input field...\n")
            input_field = await page.wait_for_selector(
                selectors["input"],
                timeout=30000
            )
            
            if not input_field:
                return Result(
                    success=False,
                    error="Input field not found",
                    duration=(datetime.now() - start_time).total_seconds()
                )
            
            # Determine message to send
            message = thread.message
            if not message and self.default_template:
                message = self.default_template.format(name=thread.name)
            if not message:
                message = self.DEFAULT_MESSAGE
            
            log.write(f"Sending message:\n{message}\n\n")
            
            # Type and send
            await input_field.click()
            await input_field.fill(message)
            await page.keyboard.press("Enter")
            await asyncio.sleep(1)
            
            # Try send button if Enter didn't work
            send_button = await page.query_selector(selectors["send_button"])
            if send_button:
                try:
                    await send_button.click()
                except Exception:
                    pass  # Button might not be clickable if Enter worked
            
            log.write("Message sent, waiting for response...\n")
            
            # Wait for and capture response
            response_text = await self._capture_response(
                page, selectors["response"], thread.timeout
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            if response_text:
                log.write(f"Response captured ({len(response_text)} chars):\n")
                log.write(f"{response_text[:500]}{'...' if len(response_text) > 500 else ''}\n\n")
                return Result(success=True, response=response_text, duration=duration)
            else:
                log.write("No response captured\n")
                return Result(success=True, response=None, duration=duration)
                
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            log.write(f"ERROR: {e}\n")
            return Result(success=False, error=str(e), duration=duration)
    
    async def _capture_response(
        self,
        page: Page,
        selector: str,
        timeout: int
    ) -> Optional[str]:
        """Wait for response to complete and capture it."""
        
        await asyncio.sleep(5)  # Initial wait for response to start
        
        start_time = datetime.now()
        last_content = ""
        stable_count = 0
        
        while (datetime.now() - start_time).total_seconds() < timeout:
            response_elements = await page.query_selector_all(selector)
            
            if response_elements:
                try:
                    current_content = await response_elements[-1].inner_text()
                    
                    # Check if content has stabilized (not streaming)
                    if current_content == last_content and len(current_content) > 20:
                        stable_count += 1
                        if stable_count >= 3:  # Stable for 3 consecutive checks
                            return current_content
                    else:
                        stable_count = 0
                        last_content = current_content
                except Exception:
                    pass
            
            await asyncio.sleep(2)
        
        # Return whatever we have after timeout
        response_elements = await page.query_selector_all(selector)
        if response_elements:
            try:
                return await response_elements[-1].inner_text()
            except Exception:
                pass
        
        return None


# ============================================
# CONVENIENCE FUNCTIONS
# ============================================

def run_config(config_path: str, profile_path: str, **kwargs) -> dict[str, Result]:
    """
    Convenience function to run automation from config file.
    
    Args:
        config_path: Path to threads.json
        profile_path: Path to Chrome profile directory
        **kwargs: Additional arguments for ChatAutomator
        
    Returns:
        Dictionary mapping thread names to Results
    """
    automator = ChatAutomator(profile_path, **kwargs)
    return automator.run(config_path)
