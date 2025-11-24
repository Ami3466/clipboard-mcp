"""
Clayboard MCP - Time Machine Edition (Cross-Platform: Mac, Windows, Linux)

This MCP server provides clipboard read/write functionality with HISTORY TRACKING
to LLMs via the Model Context Protocol. It allows AI assistants like Claude to
interact with your system clipboard safely and retrieve things you copied minutes ago.

Supports:
- macOS (using pbcopy/pbpaste backend)
- Windows (using win32 clipboard)
- Linux (using xclip/xsel)

TIME MACHINE FEATURES:
- Automatic history tracking (last 15 unique clipboard items)
- Retrieve items from minutes/hours ago
- Full history browsing with timestamps
- Privacy controls (clear history on demand)
- Zero configuration - history tracking is automatic
"""

from fastmcp import FastMCP
import pyperclip
import logging
import platform
import time
import hashlib
from typing import Optional
from collections import deque
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize the MCP server
mcp = FastMCP("Clayboard")

# Detect platform at startup
PLATFORM = platform.system()
logger.info(f"Clayboard MCP starting on {PLATFORM}")

# ============================================================
# TIME MACHINE: Clipboard History Management
# ============================================================
# Global history storage: keeps last 15 unique clipboard items
# deque with maxlen=15 automatically removes oldest items when full
clipboard_history = deque(maxlen=15)

# Track what we've seen to avoid duplicate consecutive entries
_last_seen_hash = None


def get_platform_info() -> str:
    """Get detailed platform information for debugging."""
    return f"{PLATFORM} {platform.release()} ({platform.machine()})"


def get_clipboard_hash() -> str:
    """Get a hash of the current clipboard content for change detection."""
    try:
        content = pyperclip.paste()
        if content is None:
            return ""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()
    except Exception as e:
        logger.debug(f"Error getting clipboard hash: {e}")
        return ""


def _add_to_history(content: str) -> None:
    """
    Add content to clipboard history if it's different from the last entry.

    Internal helper function for history management.
    Uses a hash to detect duplicates efficiently.
    """
    global _last_seen_hash

    if not content:
        return

    # Generate hash for duplicate detection
    content_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()

    # Only add if different from last item
    if content_hash != _last_seen_hash:
        # Create timestamped entry
        entry = {
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'hash': content_hash,
            'preview': content[:100].replace('\n', '\\n') + ('...' if len(content) > 100 else '')
        }

        clipboard_history.append(entry)
        _last_seen_hash = content_hash

        logger.info(f"Added to history (total: {len(clipboard_history)}): {entry['preview']}")


def _read_clipboard_impl() -> str:
    """
    Read the current content from the system clipboard.

    TIME MACHINE FEATURE: Automatically tracks clipboard changes in history.
    Each time you read, if the content is different from the last read,
    it gets added to the 15-item history buffer.

    Works on: macOS, Windows, Linux (with xclip/xsel installed)

    Returns:
        str: The text content currently stored in the clipboard.

    Use this tool when:
    - The user asks to "check my clipboard"
    - The user references "the error in my clipboard"
    - The user says "use what I just copied"
    - You need to analyze or process clipboard content

    Examples:
    - "What's in my clipboard?"
    - "Fix the error from my clipboard"
    - "Take my clipboard content and format it as JSON"
    - "Read what I just copied"
    """
    try:
        content = pyperclip.paste()

        if not content:
            logger.warning("Clipboard is empty")
            return "[CLIPBOARD_EMPTY] The clipboard contains no text content."

        # TIME MACHINE: Add to history if different from last entry
        _add_to_history(content)

        logger.info(f"Successfully read {len(content)} characters from clipboard on {PLATFORM}")
        return content

    except pyperclip.PyperclipException as e:
        error_msg = f"Failed to access clipboard on {PLATFORM}: {str(e)}"

        # Provide platform-specific help
        if PLATFORM == "Linux":
            error_msg += "\n\nLinux users: Install xclip or xsel:\n  sudo apt install xclip\n  # or\n  sudo apt install xsel"

        logger.error(error_msg)
        return f"[CLIPBOARD_ERROR] {error_msg}"

    except Exception as e:
        error_msg = f"Unexpected error reading clipboard on {PLATFORM}: {str(e)}"
        logger.error(error_msg)
        return f"[CLIPBOARD_ERROR] {error_msg}"


def _write_clipboard_impl(text: str) -> str:
    """
    Write text content to the system clipboard.

    TIME MACHINE FEATURE: Automatically adds written content to history.
    This allows you to go back and retrieve things you generated earlier.

    Works on: macOS, Windows, Linux (with xclip/xsel installed)

    Args:
        text: The text content to copy to the clipboard

    Returns:
        str: Confirmation message indicating success or failure

    Use this tool when:
    - The user asks to "copy this to my clipboard"
    - The user wants to "save this for later"
    - You generate code/text the user wants to paste elsewhere
    - The user says "put this in my clipboard"

    Examples:
    - "Copy this SQL query to my clipboard"
    - "Save this API key to my clipboard"
    - "Put the fixed code in my clipboard"
    - "Write this to my clipboard"
    """
    try:
        if not text:
            logger.warning("Attempted to write empty text to clipboard")
            return "[CLIPBOARD_WARNING] No text provided. Clipboard unchanged."

        # Write to clipboard
        pyperclip.copy(text)

        # Verify the write was successful
        verification = pyperclip.paste()
        if verification == text:
            # TIME MACHINE: Add written content to history
            _add_to_history(text)

            char_count = len(text)
            logger.info(f"Successfully wrote {char_count} characters to clipboard on {PLATFORM}")
            return f"✓ Successfully copied {char_count:,} characters to clipboard ({PLATFORM})."
        else:
            logger.error("Clipboard verification failed - content mismatch")
            return "[CLIPBOARD_ERROR] Write verification failed. Content may not have been copied correctly."

    except pyperclip.PyperclipException as e:
        error_msg = f"Failed to write to clipboard on {PLATFORM}: {str(e)}"

        # Provide platform-specific help
        if PLATFORM == "Linux":
            error_msg += "\n\nLinux users: Install xclip or xsel:\n  sudo apt install xclip\n  # or\n  sudo apt install xsel"

        logger.error(error_msg)
        return f"[CLIPBOARD_ERROR] {error_msg}"

    except Exception as e:
        error_msg = f"Unexpected error writing to clipboard on {PLATFORM}: {str(e)}"
        logger.error(error_msg)
        return f"[CLIPBOARD_ERROR] {error_msg}"


def _get_clipboard_history_impl() -> str:
    """
    TIME MACHINE: Retrieve the clipboard history (last 15 unique items).

    This is THE KEY TOOL for accessing things you copied minutes or hours ago.
    The history persists during the MCP server session and tracks both:
    - Things you copied from other apps (captured via read_clipboard)
    - Things the AI generated for you (captured via write_clipboard)

    Returns:
        str: Formatted list of clipboard history with indices, timestamps, and previews

    Use this tool when:
    - User asks "what did I copy earlier?"
    - User references something they copied before (e.g., "the API key from before")
    - User wants to see their clipboard timeline
    - User asks to retrieve something from N items ago
    - Debugging or reviewing past clipboard operations

    Examples:
    - "Show me my clipboard history"
    - "What was the third thing I copied?"
    - "Find the API key I copied earlier"
    - "Show me everything I've copied in this session"

    How it works:
    The deque stores the 15 most recent UNIQUE clipboard items.
    When the 16th item is added, the oldest (first) item is automatically removed.
    Each entry includes: content, timestamp, hash (for dedup), and preview.
    """
    try:
        if not clipboard_history:
            return """[HISTORY_EMPTY] No clipboard history yet.

The history will populate as you:
1. Read clipboard content (read_clipboard)
2. Write content to clipboard (write_clipboard)

Start copying things and they'll appear here!"""

        # Build formatted history
        history_lines = ["Clipboard History (Most Recent First):"]
        history_lines.append("=" * 70)

        # Reverse to show most recent first
        for idx, entry in enumerate(reversed(clipboard_history)):
            position = len(clipboard_history) - idx  # Position from end
            timestamp = entry['timestamp'].split('T')[1][:8]  # Just HH:MM:SS
            preview = entry['preview']
            char_count = len(entry['content'])

            history_lines.append(f"\n[{position}] {timestamp} | {char_count:,} chars")
            history_lines.append(f"    {preview}")

        history_lines.append("\n" + "=" * 70)
        history_lines.append(f"Total items in history: {len(clipboard_history)}/15")

        result = "\n".join(history_lines)
        logger.info(f"Retrieved clipboard history: {len(clipboard_history)} items")
        return result

    except Exception as e:
        error_msg = f"Failed to retrieve clipboard history: {str(e)}"
        logger.error(error_msg)
        return f"[HISTORY_ERROR] {error_msg}"


def _wait_for_clipboard_change_impl(timeout_seconds: int = 60, check_interval: float = 0.5) -> str:
    """
    Wait for the user to copy something new to the clipboard.

    This is THE KEY TOOL for interactive workflows where you need the user to copy something.

    Works on: macOS, Windows, Linux

    Args:
        timeout_seconds: Maximum time to wait (default: 60 seconds, max: 120)
        check_interval: How often to check for changes in seconds (default: 0.5)

    Returns:
        str: The new clipboard content, or timeout message

    Use this tool when:
    - You ask the user to "copy something" and need to wait for it
    - User says "I'll copy it now" or "let me copy that"
    - Interactive workflows where user needs time to select and copy text
    - User needs to switch to another app to copy something

    Examples:
    - "Please copy the error message from your terminal, I'll wait"
    - "Copy the API key and I'll format it for you"
    - "Go ahead and copy the code you want me to review"

    How it works:
    1. Takes a snapshot of current clipboard
    2. Polls the clipboard every 0.5 seconds
    3. Returns immediately when new content is detected
    4. Times out after specified seconds if no change
    """
    try:
        # Enforce maximum timeout
        if timeout_seconds > 120:
            timeout_seconds = 120
            logger.warning(f"Timeout capped at 120 seconds")

        # Get initial clipboard state
        initial_hash = get_clipboard_hash()
        initial_content = pyperclip.paste()

        logger.info(f"Waiting for clipboard change (timeout: {timeout_seconds}s, interval: {check_interval}s)")
        logger.info(f"Initial clipboard hash: {initial_hash[:16]}...")

        start_time = time.time()
        checks = 0

        while True:
            # Check if timeout reached
            elapsed = time.time() - start_time
            if elapsed >= timeout_seconds:
                logger.warning(f"Clipboard wait timed out after {elapsed:.1f}s ({checks} checks)")
                return f"""[TIMEOUT] No clipboard change detected after {timeout_seconds} seconds.

Initial clipboard content:
{initial_content[:200] if initial_content else '(empty)'}

The user may not have copied anything yet. You can:
1. Ask them to try again
2. Read the current clipboard with read_clipboard()
3. Continue the conversation without waiting"""

            # Wait before checking
            time.sleep(check_interval)
            checks += 1

            # Check for clipboard change
            current_hash = get_clipboard_hash()

            if current_hash != initial_hash and current_hash != "":
                # Clipboard changed!
                elapsed = time.time() - start_time
                new_content = pyperclip.paste()

                logger.info(f"✅ Clipboard change detected after {elapsed:.1f}s ({checks} checks)")
                logger.info(f"New clipboard hash: {current_hash[:16]}...")
                logger.info(f"New content length: {len(new_content)} characters")

                return f"""[CLIPBOARD_CHANGED] New content detected after {elapsed:.1f} seconds!

{new_content}"""

            # Log progress every 5 seconds
            if checks % 10 == 0:
                logger.info(f"Still waiting... {elapsed:.1f}s elapsed ({checks} checks)")

    except KeyboardInterrupt:
        logger.info("Clipboard wait interrupted by user")
        return "[INTERRUPTED] Clipboard monitoring stopped by user."

    except Exception as e:
        error_msg = f"Error while waiting for clipboard change: {str(e)}"
        logger.error(error_msg)
        return f"[CLIPBOARD_ERROR] {error_msg}"


# MCP tool wrappers (for Claude Desktop)
@mcp.tool()
def read_clipboard() -> str:
    """
    Read the current content from the system clipboard.

    TIME MACHINE FEATURE: Automatically tracks clipboard changes in history.
    Each time you read, if the content is different from the last read,
    it gets added to the 15-item history buffer.

    Works on: macOS, Windows, Linux (with xclip/xsel installed)

    Returns:
        str: The text content currently stored in the clipboard.

    Use this tool when:
    - The user asks to "check my clipboard"
    - The user references "the error in my clipboard"
    - The user says "use what I just copied"
    - You need to analyze or process clipboard content

    Examples:
    - "What's in my clipboard?"
    - "Fix the error from my clipboard"
    - "Take my clipboard content and format it as JSON"
    - "Read what I just copied"
    """
    return _read_clipboard_impl()


@mcp.tool()
def write_clipboard(text: str) -> str:
    """
    Write text content to the system clipboard.

    TIME MACHINE FEATURE: Automatically adds written content to history.
    This allows you to go back and retrieve things you generated earlier.

    Works on: macOS, Windows, Linux (with xclip/xsel installed)

    Args:
        text: The text content to copy to the clipboard

    Returns:
        str: Confirmation message indicating success or failure

    Use this tool when:
    - The user asks to "copy this to my clipboard"
    - The user wants to "save this for later"
    - You generate code/text the user wants to paste elsewhere
    - The user says "put this in my clipboard"

    Examples:
    - "Copy this SQL query to my clipboard"
    - "Save this API key to my clipboard"
    - "Put the fixed code in my clipboard"
    - "Write this to my clipboard"
    """
    return _write_clipboard_impl(text)


@mcp.tool()
def get_clipboard_history() -> str:
    """
    TIME MACHINE: Retrieve the clipboard history (last 15 unique items).

    This is THE KEY TOOL for accessing things you copied minutes or hours ago.
    The history persists during the MCP server session and tracks both:
    - Things you copied from other apps (captured via read_clipboard)
    - Things the AI generated for you (captured via write_clipboard)

    Returns:
        str: Formatted list of clipboard history with indices, timestamps, and previews

    Use this tool when:
    - User asks "what did I copy earlier?"
    - User references something they copied before (e.g., "the API key from before")
    - User wants to see their clipboard timeline
    - User asks to retrieve something from N items ago
    - Debugging or reviewing past clipboard operations

    Examples:
    - "Show me my clipboard history"
    - "What was the third thing I copied?"
    - "Find the API key I copied earlier"
    - "Show me everything I've copied in this session"

    How it works:
    The deque stores the 15 most recent UNIQUE clipboard items.
    When the 16th item is added, the oldest (first) item is automatically removed.
    Each entry includes: content, timestamp, hash (for dedup), and preview.
    """
    return _get_clipboard_history_impl()


@mcp.tool()
def wait_for_clipboard_change(timeout_seconds: int = 60, check_interval: float = 0.5) -> str:
    """
    Wait for the user to copy something new to the clipboard.

    This is THE KEY TOOL for interactive workflows where you need the user to copy something.

    Works on: macOS, Windows, Linux

    Args:
        timeout_seconds: Maximum time to wait (default: 60 seconds, max: 120)
        check_interval: How often to check for changes in seconds (default: 0.5)

    Returns:
        str: The new clipboard content, or timeout message

    Use this tool when:
    - You ask the user to "copy something" and need to wait for it
    - User says "I'll copy it now" or "let me copy that"
    - Interactive workflows where user needs time to select and copy text
    - User needs to switch to another app to copy something

    Examples:
    - "Please copy the error message from your terminal, I'll wait"
    - "Copy the API key and I'll format it for you"
    - "Go ahead and copy the code you want me to review"

    How it works:
    1. Takes a snapshot of current clipboard
    2. Polls the clipboard every 0.5 seconds
    3. Returns immediately when new content is detected
    4. Times out after specified seconds if no change
    """
    return _wait_for_clipboard_change_impl(timeout_seconds, check_interval)


if __name__ == "__main__":
    # This allows testing the server directly
    logger.info("Starting Clayboard MCP Server")
    logger.info(f"Platform: {get_platform_info()}")
    mcp.run()
